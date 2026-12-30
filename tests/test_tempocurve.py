"""Tests for amads.time.tempocurve.py"""

__author__ = "Anirudh Subramanian"

from amads.core.basics import Note
from amads.music import example
from amads.io.readscore import read_score
from amads.time.tempocurve import tempo_curve

import pytest


# result obtained from MIDI toolbox
EXPECTED_TEMPO = [
    None,
    100,
    100,
    100,
    110,
    110,
    110,
    90,
    90,
    90,
    120,
    120,
    120,
    100,
    100,
    110
]

EXPECTED_TEMPO_BREAKPOINTS = [
    (0, 100),
    (1.8, 110),
    (3.43636364, 90),
    (5.43636364, 120),
    (6.93636364, 100),
    (8.13636364, 110)
]

# result obtained from MIDI toolbox
EXPECTED_TEMPOCHANGE = [
    None,
    120,
    120,
    120,
    120,
    60,
    60,
    60,
    60
]

EXPECTED_TEMPOCHANGE_BREAKPOINTS = [(0, 120), (2, 60)]


def test_tempocurve_tempo():
    """Tests tempocurve on tempo.mid"""

    score = read_score(example.fullpath("midi/tempo.mid"), "midi")

    # there is an issue in reading the thousanths place for the onsets of
    # tempo.mid, so we round here to get the intended value as in the MIDI
    for x in score.find_all(Note):
        x.onset = round(x.onset)

    list_form = tempo_curve(score, format="miditoolbox_compatible")
    breakpoint_form = tempo_curve(score, format="breakpoints")
    _ = tempo_curve(score)
    attribute_form = [note.get("tempo") for note in score.list_all(Note)]

    print(breakpoint_form)

    assert EXPECTED_TEMPO == pytest.approx(list_form, abs=0.001)
    assert EXPECTED_TEMPO == pytest.approx(attribute_form, abs=0.001)

    assert len(EXPECTED_TEMPO_BREAKPOINTS) == len(breakpoint_form)
    for expected, actual in zip(EXPECTED_TEMPO_BREAKPOINTS, breakpoint_form):
        assert actual == pytest.approx(expected, abs=0.001)


def test_tempocurve_tempochange():
    """Tests tempocurve on the tempochange.mid"""

    score = read_score(example.fullpath("midi/tempochange.mid"), "midi")

    list_form = tempo_curve(score, format="miditoolbox_compatible")
    breakpoint_form = tempo_curve(score, format="breakpoints")
    _ = tempo_curve(score)
    attribute_form = [note.get("tempo") for note in score.list_all(Note)]

    assert EXPECTED_TEMPOCHANGE == pytest.approx(list_form, abs=0.001)
    assert EXPECTED_TEMPOCHANGE == pytest.approx(attribute_form, abs=0.001)

    assert len(EXPECTED_TEMPOCHANGE_BREAKPOINTS) == len(breakpoint_form)
    for expected, actual in zip(EXPECTED_TEMPOCHANGE_BREAKPOINTS, breakpoint_form):
        assert actual == pytest.approx(expected, abs=0.001)


def test_tempocurve_invalid():
    """Tests tempocurve on an invalid format"""

    score = read_score(example.fullpath("midi/tempochange.mid"), "midi")
    with pytest.raises(ValueError):
        tempo_curve(score, format="invalid")