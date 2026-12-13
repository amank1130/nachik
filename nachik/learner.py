"""A deliberately small, trainable baseline; not an LLM or arithmetic engine."""

from math import exp, log
from random import Random


class Learner:
    def __init__(self, seed):
        rng = Random(seed)
        self.weights = [rng.uniform(-0.05, 0.05) for _ in range(3)]
        self.bias = 0.0
        self.updates = 0

    def probability(self, task):
        score = self.bias + sum(w * x for w, x in zip(self.weights, task.features()))
        return 1 / (1 + exp(-max(-40, min(40, score))))

    def predict(self, task):
        return int(self.probability(task) >= 0.5)

    def fit(self, examples, epochs, learning_rate, rng):
        order = list(range(len(examples)))
        for _ in range(epochs):
            rng.shuffle(order)
            for i in order:
                task, answer = examples[i]
                error = self.probability(task) - answer
                for j, feature in enumerate(task.features()):
                    self.weights[j] -= learning_rate * error * feature
                self.bias -= learning_rate * error
                self.updates += 1

    def state(self):
        return {"weights": self.weights[:], "bias": self.bias, "updates": self.updates}


def evaluate(model, examples):
    correct, loss, brier = 0, 0.0, 0.0
    for task, answer in examples:
        p = max(1e-12, min(1 - 1e-12, model.probability(task)))
        correct += int(model.predict(task) == answer)
        loss -= answer * log(p) + (1 - answer) * log(1 - p)
        brier += (p - answer) ** 2
    n = len(examples)
    return {"accuracy": correct / n, "correct": correct, "count": n,
            "log_loss": loss / n, "brier_score": brier / n}
