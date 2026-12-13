"""From Zero learner. Use only the starter vocabulary and checker feedback."""
from collections import Counter, defaultdict
from random import Random

WORDS = [str(i) for i in range(10)] + "add mul sub dup swap drop".split()


class Student:
    def __init__(self, seed, device):
        self.random = Random(seed)
        self.counts = defaultdict(Counter)
        self.round = 0

    def step(self, ask):
        r = self.random
        self.round += 1
        for _ in range(1000):
            tokens = r.choices(WORDS, k=r.randint(1, min(12, 2 + self.round)))
            program = " ".join(tokens)
            guess = r.randrange(10)
            # Require consistent feedback before reinforcing a guess.
            for _ in range(10):
                reply = ask(program, guess)
                if reply not in ("broken", "yes", "no"):
                    raise ValueError("Unexpected feedback")
                if reply != "yes":
                    break
            else:
                for length in range(1, min(4, len(tokens)) + 1):
                    self.counts[tuple(tokens[-length:])][guess] += 1

    def answer(self, programs):
        predictions = []
        for program in programs:
            tokens = program.split()
            for length in range(min(4, len(tokens)), 0, -1):
                counts = self.counts.get(tuple(tokens[-length:]))
                if counts and counts.total() >= 4:
                    predictions.append(counts.most_common(1)[0][0])
                    break
            else:
                predictions.append(0)
        return predictions
