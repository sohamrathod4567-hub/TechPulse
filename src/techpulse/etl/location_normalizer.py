"""
Location name normalization for TechPulse.

Job boards spell one city many ways ("Zurich HQ", "Zürich, Switzerland").
These pure helpers reduce a raw location to a single canonical place name so
that rankings and comparisons count each city once.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

REMOTE_LABEL = "Remote"

_COUNTRY_ALIASES: Dict[str, str] = {
    "germany": "Germany",
    "deutschland": "Germany",
    "netherlands": "Netherlands",
    "the netherlands": "Netherlands",
    "nederland": "Netherlands",
    "switzerland": "Switzerland",
    "schweiz": "Switzerland",
    "suisse": "Switzerland",
    "austria": "Austria",
    "österreich": "Austria",
    "france": "France",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "europe": "Europe",
}

_CITY_ALIASES: Dict[str, str] = {
    "zürich": "Zurich",
    "zuerich": "Zurich",
    "münchen": "Munich",
    "muenchen": "Munich",
    "köln": "Cologne",
    "koeln": "Cologne",
    "düsseldorf": "Düsseldorf",
    "duesseldorf": "Düsseldorf",
    "dusseldorf": "Düsseldorf",
    "hannover": "Hanover",
    "nürnberg": "Nuremberg",
    "frankfurt": "Frankfurt am Main",
    "frankfurt/main": "Frankfurt am Main",
    "genève": "Geneva",
    "genf": "Geneva",
    "berne": "Bern",
    "luzern": "Lucerne",
    "basel-stadt": "Basel",
    "wien": "Vienna",
    "den bosch": "'s-Hertogenbosch",
    "den haag": "The Hague",
    "paris la défense": "Paris",
    "battersea power station": "London",
    "uk london": "London",
    "strava london": "London",
}

_ALIASES: Dict[str, str] = {**_COUNTRY_ALIASES, **_CITY_ALIASES}

_REMOTE_RE = re.compile(
    r"\b(?:remote(?:\s+job)?|home[\s\-]?office|poste\s+à\s+distance|"
    r"télétravail|werken\s+op\s+afstand)\b",
    re.IGNORECASE,
)
# Words that describe the workplace rather than the place
_NOISE_RE = re.compile(
    r"\b(?:offices?|hq|headquarters?|headquater|hybrid|flexible|employee)\b",
    re.IGNORECASE,
)
_PARENTHETICAL_RE = re.compile(r"\([^)]*\)")
_EDGE_JUNK = " \t\xa0-–—,;:/|"


def _tidy(text: str) -> str:
    """Drop emoji/flags, collapse whitespace and separators left by removed words."""
    text = re.sub(r"[^\w\s\-–—,;:/|.'’&]", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s[-–—](?:\s[-–—])*\s", " - ", text)
    return text.strip(_EDGE_JUNK)


def _without_remote_words(raw: str) -> str:
    text = _PARENTHETICAL_RE.sub(" ", raw)
    return _tidy(_NOISE_RE.sub(" ", _REMOTE_RE.sub(" ", text)))


def normalize_location(raw: Any) -> Optional[str]:
    """
    Reduce a raw location to one canonical place name.

    Returns None for missing input, 'Remote' when only a remote marker is given,
    and otherwise the first listed place with known spellings merged.
    """
    if not isinstance(raw, str) or not raw.strip():
        return None

    place = _without_remote_words(raw)
    if not place:
        return REMOTE_LABEL if _REMOTE_RE.search(raw) else raw.strip()

    parts = [part.strip(_EDGE_JUNK) for part in re.split(r"[;,]", place)]
    # Skip empty parts and bare postcodes
    named = [part for part in parts if part and not part.isdigit()]
    if not named:
        return raw.strip()

    # "Paris - La Défense" -> "Paris"; hyphenated names have no spaces and are kept
    name = named[0].split(" - ")[0].strip(_EDGE_JUNK)
    canonical = _ALIASES.get(name.casefold())
    if canonical:
        return canonical
    if name.isupper() and len(name) > 3:
        return name.title()
    return name


def is_remote_location(raw: Any) -> bool:
    """
    Return True when a location says the job itself is remote.

    'Homeoffice' and 'Remote - Germany' qualify. 'Remote – South England' and
    'Berlin (remote possible)' do not, because they are tied to a place.
    """
    if not isinstance(raw, str) or not _REMOTE_RE.search(raw):
        return False
    place = _without_remote_words(raw)
    return not place or place.casefold() in _COUNTRY_ALIASES


__all__ = ["REMOTE_LABEL", "is_remote_location", "normalize_location"]
