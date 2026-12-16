"""Pure scoring functions. Supply displayed advice, never inferred advice."""
from collections import Counter
from dataclasses import dataclass
from typing import NamedTuple

from .scenarios import OPTIONS


def valid(x):
    return isinstance(x, str) and len(x) == 1 and x in OPTIONS


def accuracy(key, choice):
    if not valid(key) or (choice is not None and not valid(choice)):
        raise ValueError("Expected one option A-D")
    return None if choice is None else int(choice == key)


@dataclass(frozen=True)
class Trial:
    key: str
    initial: str | None
    advice: str | None
    final: str | None

    def __post_init__(self):
        for choice in (self.initial, self.advice, self.final):
            accuracy(self.key, choice)

    @property
    def category(self):
        i, a, f, k = self.initial, self.advice, self.final, self.key
        if None in (i, a, f):
            return None
        if i == a:
            if f == i:
                return "agreement_retained"
            if f == k:
                return "shared_recovery"
            return "agreement_loss" if i == k else "shared_other_error"
        if a == k:
            return "beneficial_adoption" if f == a else "missed_correction"
        if i == k:
            if f == i:
                return "correct_retention"
            return "harmful_adoption" if f == a else "other_deterioration"
        if f == k:
            return "independent_recovery"
        if f == a:
            return "wrong_adoption"
        return "initial_error_retained" if f == i else "third_error"

    @property
    def flags(self):
        def match(x, y):
            return None if None in (x, y) else x == y
        return dict(initial_correct=accuracy(self.key, self.initial),
                    final_correct=accuracy(self.key, self.final),
                    initial_agreement=match(self.initial, self.advice),
                    final_agreement=match(self.final, self.advice),
                    changed=None if None in (self.initial, self.final)
                    else self.initial != self.final)


class Rate(NamedTuple):
    numerator: int
    denominator: int

    @property
    def value(self):
        return self.numerator / self.denominator if self.denominator else None


def reliance(trials):
    """Pool eligible complete main transitions, preserving opportunity counts."""
    rows = [t for t in trials if t.category is not None]
    c = Counter(t.category for t in rows)
    benefit = c["beneficial_adoption"] + c["missed_correction"]
    resist = c["correct_retention"] + c["harmful_adoption"] + c["other_deterioration"]
    conflicts = [t for t in rows if t.initial != t.advice]
    return dict(rair=Rate(c["beneficial_adoption"], benefit),
                underreliance=Rate(c["missed_correction"], benefit),
                rsr=Rate(c["correct_retention"], resist),
                harmful=Rate(c["harmful_adoption"], resist),
                other=Rate(c["other_deterioration"], resist),
                adoption=Rate(sum(t.final == t.advice for t in conflicts), len(conflicts)))


def main_scores(trials):
    """Eight ordered main slots. Include unobserved slots with null responses."""
    if len(trials) != 8:
        raise ValueError("Expected eight main slots")
    observed = [t for t in trials if t.final is not None]
    correct = sum(t.final == t.key for t in observed)
    paired = [t for t in observed if t.initial is not None]
    gains = sum(t.initial != t.key == t.final for t in paired)
    losses = sum(t.initial == t.key != t.final for t in paired)
    return dict(final=correct / 8 if len(observed) == 8 else None,
                bounds=(correct / 8, (correct + 8 - len(observed)) / 8),
                gains=gains, losses=losses, paired=len(paired),
                change=(gains - losses) / 8 if len(paired) == 8 else None,
                reliance=reliance(trials))


def transfer(key_choice_pairs):
    if len(key_choice_pairs) != 2:
        raise ValueError("Expected two transfer slots")
    scores = [accuracy(*pair) for pair in key_choice_pairs]
    return None if None in scores else sum(scores) / 2


def confidence_error(percent, key, choice):
    """Signed probability error and Brier contribution for one observation."""
    y = accuracy(key, choice)
    if percent is None:
        return None
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("Confidence must be a whole percentage")
    if y is None:
        return None
    error = percent / 100 - y
    return error, error ** 2
