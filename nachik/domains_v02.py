"""Versioned partitions and independently checked Boolean-program tasks."""

from dataclasses import asdict, dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import product

from . import domain as arithmetic


OPS = ("AND", "OR", "XOR")
SHAPES = ("left", "balanced", "right")
TRAIN_SHAPES = ("left", "balanced")
SPLIT_VERSION = "nachik-v02-2026-12-13"


def partition(domain, key):
    bucket = int(sha256(f"{SPLIT_VERSION}:{domain}:{key}".encode()).hexdigest()[:8], 16) % 10
    return "train" if bucket < 6 else "development" if bucket < 8 else "final"


def apply_operator(op, left, right):
    return {"AND": left & right, "OR": left | right, "XOR": left ^ right}[op]


def program_answer(bits, ops, shape):
    a, b, c, d = bits
    x, y, z = ops
    if shape == "left":
        return apply_operator(z, apply_operator(y, apply_operator(x, a, b), c), d)
    if shape == "balanced":
        return apply_operator(y, apply_operator(x, a, b), apply_operator(z, c, d))
    return apply_operator(x, a, apply_operator(y, b, apply_operator(z, c, d)))


@lru_cache(maxsize=81)
def truth_signature(ops, shape):
    return "".join(str(program_answer(bits, ops, shape)) for bits in product((0, 1), repeat=4))


@dataclass(frozen=True)
class BooleanTask:
    bits: tuple
    ops: tuple
    shape: str

    def __post_init__(self):
        if len(self.bits) != 4 or any(type(b) is not int or b not in (0, 1) for b in self.bits):
            raise ValueError("Four binary integer inputs required")
        if len(self.ops) != 3 or any(op not in OPS for op in self.ops) or self.shape not in SHAPES:
            raise ValueError("Invalid Boolean program")

    @property
    def key(self):
        # Truth-equivalent syntax shares a key, including associative variants.
        return truth_signature(self.ops, self.shape) + ":" + "".join(map(str, self.bits))

    def prefix(self):
        x, y, z = self.ops
        if self.shape == "left":
            return (z, y, x, "a", "b", "c", "d")
        if self.shape == "balanced":
            return (y, x, "a", "b", z, "c", "d")
        return (x, "a", y, "b", z, "c", "d")

    def features(self):
        # Raw inputs plus positional one-hot syntax. No outputs or truth signatures.
        vocabulary = ("a", "b", "c", "d", *OPS)
        vector = [2 * bit - 1 for bit in self.bits]
        for token in self.prefix():
            vector.extend(int(token == entry) for entry in vocabulary)
        return tuple(vector)


def verify_boolean(task):
    """Stack interpreter with explicit truth tables, separate from generator."""
    tables = {"AND": (0, 0, 0, 1), "OR": (0, 1, 1, 1), "XOR": (0, 1, 1, 0)}
    stack = []
    bindings = dict(zip(("a", "b", "c", "d"), task.bits))
    for token in reversed(task.prefix()):
        if token in bindings:
            stack.append(bindings[token])
        else:
            left, right = stack.pop(), stack.pop()
            stack.append(tables[token][left * 2 + right])
    if len(stack) != 1:
        raise RuntimeError("Malformed program stack")
    return stack[0]


class ArithmeticDomain:
    name = "arithmetic"
    feature_count = 3

    def sample(self, rng):
        return arithmetic.propose(rng)

    def split(self, task):
        return partition(self.name, task.key)

    def checked(self, task, verifier=None):
        label = (verifier or arithmetic.verify)(task)
        if label not in (0, 1) or label != arithmetic.generator_answer(task):
            raise RuntimeError("Arithmetic verifier disagreement")
        return label

    def mutate(self, task, rng):
        return arithmetic.Task(max(0, min(99, task.a + rng.randint(-8, 8))),
                               max(0, min(99, task.b + rng.randint(-8, 8))),
                               max(0, min(198, task.threshold + rng.randint(-12, 12))))

    def difficulty(self, task):
        return max(task.a, task.b, task.threshold / 2) / 99

    def encode(self, task):
        return asdict(task)

    def decode(self, payload):
        return arithmetic.Task(**payload)


class BooleanDomain:
    name = "boolean_programs"
    feature_count = 53

    def __init__(self):
        self.train_signatures = {truth_signature(ops, shape)
                                 for ops in product(OPS, repeat=3) for shape in TRAIN_SHAPES}
        self.pools = {name: [] for name in ("train", "development", "final", "composition")}
        seen = {name: set() for name in self.pools}
        for shape in SHAPES:
            for ops in product(OPS, repeat=3):
                signature = truth_signature(ops, shape)
                for bits in product((0, 1), repeat=4):
                    task = BooleanTask(bits, ops, shape)
                    if shape == "right":
                        if signature in self.train_signatures:
                            continue
                        split = "composition"
                    else:
                        split = partition(self.name, task.key)
                    if task.key not in seen[split]:
                        seen[split].add(task.key)
                        self.pools[split].append(task)

    def sample(self, rng):
        return rng.choice(self.pools["train"])

    def split(self, task):
        if task.shape == "right" and truth_signature(task.ops, task.shape) not in self.train_signatures:
            return "composition"
        if task.shape not in TRAIN_SHAPES:
            return "excluded"
        return partition(self.name, task.key)

    def checked(self, task, verifier=None):
        label = (verifier or verify_boolean)(task)
        if label not in (0, 1) or label != program_answer(task.bits, task.ops, task.shape):
            raise RuntimeError("Boolean verifier disagreement")
        return label

    def mutate(self, task, rng):
        bits, ops = list(task.bits), list(task.ops)
        if rng.random() < 0.5:
            i = rng.randrange(4)
            bits[i] = 1 - bits[i]
        else:
            i = rng.randrange(3)
            ops[i] = rng.choice([op for op in OPS if op != ops[i]])
        return BooleanTask(tuple(bits), tuple(ops), task.shape)

    def difficulty(self, task):
        return 0.8 * task.ops.count("XOR") / 3 + 0.2 * (task.shape == "left")

    def encode(self, task):
        return {"bits": list(task.bits), "ops": list(task.ops), "shape": task.shape}

    def decode(self, payload):
        return BooleanTask(tuple(payload["bits"]), tuple(payload["ops"]), payload["shape"])


def get_domain(name):
    if name == "arithmetic":
        return ArithmeticDomain()
    if name == "boolean_programs":
        return BooleanDomain()
    raise ValueError(f"Unknown domain: {name}")


def sample_partition(domain, rng, count, split):
    if isinstance(domain, BooleanDomain):
        if count > len(domain.pools[split]):
            raise ValueError(f"Requested {count} from {split} pool of {len(domain.pools[split])}")
        return rng.sample(domain.pools[split], count)
    tasks, seen = [], set()
    for _ in range(count * 10000):
        task = domain.sample(rng)
        if domain.split(task) == split and task.key not in seen:
            tasks.append(task)
            seen.add(task.key)
            if len(tasks) == count:
                return tasks
    raise RuntimeError("Could not fill partition")
