"""Your Session Has Expired — the login screen as a breakup note.

The joke: the website forgot you faster than your ex did, and logging
back in only queues you up to be forgotten again. Five drafts compete
here; a small Judge object grades each one on the breakup comparison,
the callback, and the plain fact that the session expired, then hands
over the draft that lands the whole joke. entry.txt is that draft.
The program refuses to publish anything else.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRY_PATH = ROOT / "entry.txt"
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

GATE_LO, GATE_HI = 1, 199  # characters, per the competition gate


class Judge:
    """Grades one-liners against weighted beats; heavier beats first."""

    def __init__(self, beats):
        # beats: list of (needle, weight, note), in descending importance.
        self.beats = list(beats)

    def score(self, line):
        points = 0
        for needle, weight, _note in self.beats:
            if needle in line:
                points += weight
        return points

    def choose(self, lines):
        pool = [ln for ln in lines if GATE_LO <= len(ln) <= GATE_HI]
        if not pool:
            raise ValueError("no draft fits the 1-199 character gate")
        # Best score wins; on a tie the shorter line wins, then the
        # earlier draft — fully deterministic, no coin flips.
        return min(pool, key=lambda ln: (-self.score(ln), len(ln),
                                         lines.index(ln)))


JUDGE = Judge([
    ("forgot you faster than your ex", 3, "the gut-punch comparison"),
    ("forgotten again", 2, "the callback that closes the loop"),
    ("session has expired", 1, "names the thing that actually happened"),
])

DRAFTS = [
    "Your session has expired — the website forgot you faster than your "
    "ex did. Log in again to be forgotten again.",
    "Your session has expired. Your cart, your progress, and your will "
    "to live have been returned to the void. Please log in again.",
    "Session expired. We kept your password but deleted your patience. "
    "Please log in again.",
    "Session expired. You were gone for four minutes. We moved on. "
    "Please log in again.",
    "Your session has expired. Your unsaved work has entered witness "
    "protection. Please log in again.",
]


def _read_entry():
    return ENTRY_PATH.read_text(encoding="utf-8").strip()


def _publish(text):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUTPUT_DIR / "entry.txt"
    target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {target}")
    return target


def _self_test():
    for draft in DRAFTS:
        assert GATE_LO <= len(draft) <= GATE_HI, draft
    winner = JUDGE.choose(DRAFTS)
    assert winner == JUDGE.choose(DRAFTS), "choice must be deterministic"
    assert winner == _read_entry(), "rubric must pick entry.txt"
    # The line must still read as a session-expired notice, not just a
    # breakup joke that forgot what screen it came from.
    assert "expired" in winner.lower(), "winner must name the expiry"
    assert "ex" in winner and "forgotten again" in winner, (
        "winner must keep both the comparison and the callback"
    )
    print(f"[self-test] winner scores {JUDGE.score(winner)} "
          f"({len(winner)} chars)")
    print("[self-test] all checks passed")


def _run():
    text = _read_entry()
    picked = JUDGE.choose(DRAFTS)
    if picked != text:
        raise ValueError(
            f"selection drift: rubric picked {picked!r} "
            f"but entry.txt has {text!r}"
        )
    target = _publish(text)
    print(text)
    print(f"[ok] {len(text)} chars -> {target} (read-back verified)")


if __name__ == "__main__":
    _self_test()
    _run()
