"""Unit coverage for the text-only normalizer, without importing a TTS engine."""

import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine" / "audio" / "tts_normalizer.py"
spec = importlib.util.spec_from_file_location("tts_normalizer", MODULE_PATH)
assert spec is not None and spec.loader is not None
normalizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalizer)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("$3.79B", "3.79 billion dollars"),
        ("$120M", "120 million dollars"),
        ("$12.5 million", "12.5 million dollars"),
        ("$50K", "50 thousand dollars"),
        ("$0.75", "0.75 dollars"),
        ("$500", "500 dollars"),
        ("Budget: $2B, $50k.", "Budget: 2 billion dollars, 50 thousand dollars."),
    ],
)
def test_normalize_currency(source, expected):
    assert normalizer.normalize_currency(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("212GB", "212 gigabytes"),
        ("1.5 tb", "1.5 terabytes"),
        ("500MB", "500 megabytes"),
        ("132M hours", "132 million hours"),
        ("2.5M users", "2.5 million users"),
        ("132M", "132 million"),
        ("GB, X212GB and 212GBps", "GB, X212GB and 212GBps"),
    ],
)
def test_normalize_units_and_quantities(source, expected):
    assert normalizer.normalize_units_and_quantities(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("NASA", "Nah-sah"),
        ("NATO", "Nay-toe"),
        ("FBI, CIA!", "F B I, C I A!"),
        ("SAM.gov", "Sam dot gov"),
        ("ICE and ImmigrationOS", "Ice and Immigration O S"),
        ("nasa and fbi", "nasa and fbi"),
        ("NASA2 XNASA FBI1", "NASA2 XNASA FBI1"),
    ],
)
def test_normalize_acronyms_for_tts(source, expected):
    assert normalizer.normalize_acronyms_for_tts(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Three \u2014 99 points", "Three... 99 points"),
        ("Five \u2013 first result", "Five... first result"),
        ("And one - last result", "And one... last result"),
        ("Rank #2: runner up", "Rank #2... runner up"),
        ("One already normalized", "One already normalized"),
    ],
)
def test_normalize_countdown_ranks(source, expected):
    assert normalizer.normalize_countdown_ranks(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("", ""),
        ("  \t\n  ", ""),
        ("  10 gigabytes, 5 dollars.  ", "10 gigabytes, 5 dollars."),
        ("Rank #2: NASA spent $1.5M; 500MB....",
         "Rank #2... Nah-sah spent 1.5 million dollars, 500 megabytes..."),
        ("A quiet start \u2014 a quick finish \u2013 then rest",
         "A quiet start, a quick finish, then rest"),
    ],
)
def test_normalize_for_tts(source, expected):
    assert normalizer.normalize_for_tts(source) == expected


def test_percentage_does_not_lose_its_value():
    # The current normalizer has no dedicated percentage expansion.
    # This test checks preservation, not spoken percentage formatting.
    assert normalizer.normalize_for_tts("15% of 2GB") == "15% of 2 gigabytes"
