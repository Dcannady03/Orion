"""Strip invisible Unicode from incoming text before it reaches the model.

Emoji smuggling / hidden-Unicode prompt injection hides instructions in
characters a human cannot see but a model still reads as tokens: Unicode
tag characters, variation selectors, zero-width characters, and bidi
controls. This module is the single choke point for removing them.

What it does:
- NFKC-normalize (collapses fullwidth / compatibility forms).
- Strip Unicode category Cf (format characters): zero-width space /
  joiner / non-joiner, word joiner, BOM, tag characters U+E0000-U+E007F,
  bidi controls U+202A-U+202E / U+2066-U+2069.
- Strip variation selectors U+FE00-U+FE0F and U+E0100-U+E01EF.
- Strip Unicode category Cc (control characters) except newline and tab.

What it deliberately does NOT do:
- Homoglyph / confusable detection (e.g. Cyrillic "a" vs Latin "a") is
  out of scope for v1.
- It does not strip combining marks (category Mn) in general, so accented
  characters written with combining marks survive (NFKC may compose them).
- ZWJ (U+200D) is Cf, so compound emoji joined with ZWJ decompose into
  their parts. Simple emoji survive unchanged.
"""
from __future__ import annotations

import unicodedata

_VARIATION_SELECTOR_RANGES = (
    (0xFE00, 0xFE0F),
    (0xE0100, 0xE01EF),
)

_KEEP_CONTROLS = {"\n", "\t"}


def _is_variation_selector(char: str) -> bool:
    code = ord(char)
    return any(start <= code <= end for start, end in _VARIATION_SELECTOR_RANGES)


def _is_invisible(char: str) -> bool:
    """Return True when ``char`` is hidden formatting/control text to remove."""
    category = unicodedata.category(char)
    if category == "Cf":
        return True
    if _is_variation_selector(char):
        return True
    if category == "Cc" and char not in _KEEP_CONTROLS:
        return True
    return False


def sanitize_incoming_text(text: str) -> tuple[str, int]:
    """Remove hidden-Unicode characters from ``text``.

    Returns ``(cleaned_text, removed_count)`` so callers can log how much
    invisible content was stripped.
    """
    if not isinstance(text, str):
        raise TypeError("sanitize_incoming_text requires a string.")
    normalized = unicodedata.normalize("NFKC", text)
    removed = 0
    kept: list[str] = []
    for char in normalized:
        if _is_invisible(char):
            removed += 1
        else:
            kept.append(char)
    return "".join(kept), removed
