"""Small nonlinear student, with no arithmetic or Boolean-solving routines."""

from math import exp, sqrt, tanh
from random import Random

from .learner import Learner


class MLP:
    def __init__(self, seed, inputs=53, hidden=16):
        rng = Random(seed)
        radius = sqrt(6 / (inputs + hidden))
        self.input_weights = [[rng.uniform(-radius, radius) for _ in range(inputs)] for _ in range(hidden)]
        self.hidden_bias = [0.0] * hidden
        self.output_weights = [rng.uniform(-0.3, 0.3) for _ in range(hidden)]
        self.bias = 0.0
        self.updates = 0

    def forward(self, task):
        active = [(i, x) for i, x in enumerate(task.features()) if x]
        hidden = [tanh(b + sum(row[i] * x for i, x in active))
                  for row, b in zip(self.input_weights, self.hidden_bias)]
        score = self.bias + sum(w * h for w, h in zip(self.output_weights, hidden))
        return 1 / (1 + exp(-max(-40, min(40, score)))), hidden, active

    def probability(self, task):
        return self.forward(task)[0]

    def predict(self, task):
        return int(self.probability(task) >= 0.5)

    def fit(self, examples, epochs, learning_rate, rng):
        order = list(range(len(examples)))
        for _ in range(epochs):
            rng.shuffle(order)
            for i in order:
                task, answer = examples[i]
                probability, hidden, active = self.forward(task)
                error = probability - answer
                for j, activation in enumerate(hidden):
                    delta = error * self.output_weights[j] * (1 - activation * activation)
                    self.output_weights[j] -= learning_rate * error * activation
                    self.hidden_bias[j] -= learning_rate * delta
                    for index, value in active:
                        self.input_weights[j][index] -= learning_rate * delta * value
                self.bias -= learning_rate * error
                self.updates += 1

    def state(self):
        return {"input_weights": [row[:] for row in self.input_weights],
                "hidden_bias": self.hidden_bias[:], "output_weights": self.output_weights[:],
                "bias": self.bias, "updates": self.updates}


def make_student(domain, seed, hidden):
    return Learner(seed) if domain.name == "arithmetic" else MLP(seed, domain.feature_count, hidden)


def restore_student(domain, state, hidden):
    model = make_student(domain, 0, hidden)
    for key, value in state.items():
        if not hasattr(model, key):
            raise ValueError("Unexpected model state field")
        setattr(model, key, value)
    if set(state) != set(model.state()):
        raise ValueError("Incomplete model state")
    return model
