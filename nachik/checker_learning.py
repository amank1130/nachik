"""Feedback-only learner. No task solver, correct-label API, or evaluation import."""

from dataclasses import dataclass
from random import Random

from .students_v02 import MLP


@dataclass(frozen=True)
class Prompt:
    identifier: int
    vector: tuple

    def features(self):
        return self.vector


class Student:
    def __init__(self, seed, inputs=106, hidden=16):
        self.models = [MLP(seed + i, inputs, hidden) for i in range(2)]

    def probabilities(self, prompt):
        a, b = [m.probability(prompt) for m in self.models]
        return [(a if c & 2 else 1-a) * (b if c & 1 else 1-b) for c in range(4)]

    def predict(self, prompt):
        probabilities = self.probabilities(prompt)
        return max(range(4), key=probabilities.__getitem__)

    def propose(self, prompt, rng, exploration):
        if rng.random() < exploration:
            return rng.randrange(4)
        point = rng.random()
        for candidate, probability in enumerate(self.probabilities(prompt)):
            point -= probability
            if point <= 0:
                return candidate
        return 3

    def accept(self, prompt, candidate, learning_rate, rng):
        # Targets are the student's own proposed bits, never checker-supplied labels.
        for model, bit in zip(self.models, (candidate >> 1, candidate & 1)):
            model.fit([(prompt, bit)], 1, learning_rate, rng)

    def state(self):
        return [model.state() for model in self.models]

    @classmethod
    def restore(cls, state, inputs=106, hidden=16):
        student = cls(0, inputs, hidden)
        if not isinstance(state, list) or len(state) != 2:
            raise ValueError('Two model states required')
        for model, saved in zip(student.models, state):
            if set(saved) != set(model.state()):
                raise ValueError('Invalid model state')
            for key, value in saved.items():
                setattr(model, key, value)
        return student


def train(student, prompts, check, seed, learning_rate=0.03, exploration=0.3):
    """Only boolean feedback crosses check(identifier, candidate)."""
    if not 0 <= exploration <= 1 or not 0 < learning_rate <= 1:
        raise ValueError('Invalid training parameters')
    proposals, updates = Random(seed), Random(seed + 1)
    trace = []
    for prompt in prompts:
        candidate = student.propose(prompt, proposals, exploration)
        accepted = check(prompt.identifier, candidate)
        if type(accepted) is not bool:
            raise TypeError('Checker must return a bool, never a label or score')
        if accepted:
            student.accept(prompt, candidate, learning_rate, updates)
        trace.append({'identifier': prompt.identifier, 'candidate': candidate,
                      'accepted': accepted})
    return trace
