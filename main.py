"""Your Session Has Expired entry: deterministic one-liner writer.

The session-expired screen rewritten as a breakup: the site forgot
you faster than your ex did, and logging back in only sets up the next
forgetting. Comic timing first, gut punch second.
"""

import os
from pathlib import Path

ENTRY = Path(__file__).with_name("entry.txt")
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

CANDIDATES = ['Your session has expired — the website forgot you faster than your ex did. Log in again to be forgotten again.', 'Your session has expired. Your cart, your progress, and your will to live have been returned to the void. Please log in again.', 'Session expired. We kept your password but deleted your patience. Please log in again.', 'Session expired. You were gone for four minutes. We moved on. Please log in again.', 'Your session has expired. Your unsaved work has entered witness protection. Please log in again.']


def load_entry() -> str:
    text = ENTRY.read_text(encoding="utf-8").strip()
    if not 1 <= len(text) <= 199:
        raise ValueError(f"entry must be 1-199 chars, got {len(text)}")
    return text


def score_line(line: str) -> tuple[int, int]:
    """Rubric: reward the gut-punch comparison (forgot faster than your ex) plus the callback (forgotten again). Flat restatements of the original message score low."""
    score = 0
    score += 1 if 'forgot you faster than your ex' in line else 0
    score += 1 if 'forgotten again' in line else 0
    score += 1 if 'session has expired' in line else 0
    return (score, -len(line))


def select_line(candidates: list[str] = CANDIDATES) -> str:
    valid = [c for c in candidates if 1 <= len(c) <= 199]
    if not valid:
        raise ValueError("no candidate fits the gate")
    return max(valid, key=score_line)


def main() -> None:
    text = load_entry()
    picked = select_line()
    if picked != text:
        raise ValueError(
            f"selection drift: rubric picked {picked!r} but entry.txt has {text!r}"
        )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "entry.txt"
    out.write_text(text, encoding="utf-8")
    if out.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {out}")
    print(text)
    print(f"[ok] {len(text)} chars -> {out} (read-back verified)")


def _self_test() -> None:
    for cand in CANDIDATES:
        assert 1 <= len(cand) <= 199, cand
    assert select_line() == select_line(), "selection must be deterministic"
    assert select_line() == load_entry(), "winner must match entry.txt"
    print("[self-test] all checks passed")


if __name__ == "__main__":
    _self_test()
    main()
