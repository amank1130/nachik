"""A bounded arithmetic domain; solutions never appear in learner features."""

from dataclasses import dataclass
from hashlib import sha256
from random import Random


@dataclass(frozen=True)
class Task:
    a: int
    b: int
    threshold: int

    def __post_init__(self):
        if any(type(x) is not int for x in (self.a, self.b, self.threshold)):
            raise ValueError("Task values must be integers")
        if not (0 <= self.a <= 99 and 0 <= self.b <= 99 and 0 <= self.threshold <= 198):
            raise ValueError("Task outside the registered domain")

    @property
    def key(self):
        # Swapping operands cannot move a semantically identical task across splits.
        return f"{min(self.a, self.b)}:{max(self.a, self.b)}:{self.threshold}"

    @property
    def split(self):
        return "test" if int(sha256(self.key.encode()).hexdigest()[:8], 16) % 5 == 0 else "train"

    def features(self):
        # Inputs only. No sum, difference, rule, label, or checker trace.
        return (self.a / 99 - 0.5, self.b / 99 - 0.5, self.threshold / 198 - 0.5)


def propose(rng: Random):
    return Task(rng.randrange(100), rng.randrange(100), rng.randrange(199))


def generator_answer(task: Task):
    """One implementation, used only to audit generated questions."""
    return int(task.a + task.b >= task.threshold)


def verify(task: Task):
    """Independent decimal-column addition; no learner or generator calls.

    Different implementation catches some coding errors, not a proof that either
    implementation or the domain specification is universally correct.
    """
    left, right = str(task.a)[::-1], str(task.b)[::-1]
    carry, digits = 0, []
    for i in range(max(len(left), len(right))):
        value = carry
        if i < len(left):
            value += ord(left[i]) - ord("0")
        if i < len(right):
            value += ord(right[i]) - ord("0")
        digits.append(chr(ord("0") + value % 10))
        carry = value // 10
    if carry:
        digits.append(chr(ord("0") + carry))
    total = "".join(reversed(digits)).lstrip("0") or "0"
    bound = str(task.threshold)
    return int(len(total) > len(bound) or (len(total) == len(bound) and total >= bound))


def checked_answer(task: Task):
    answer = verify(task)
    if answer != generator_answer(task):
        raise RuntimeError(f"Verifier disagreement: {task.key}")
    return answer


def fingerprint(tasks):
    return sha256("\n".join(sorted(task.key for task in tasks)).encode()).hexdigest()


def uniform_tasks(rng, count, split, seen=None):
    used = set() if seen is None else seen
    tasks = []
    for _ in range(max(10000, count * 1000)):
        task = propose(rng)
        if task.split == split and task.key not in used:
            tasks.append(task)
            used.add(task.key)
            if len(tasks) == count:
                return tasks
    raise RuntimeError("Could not fill unique task budget")
