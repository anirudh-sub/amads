from amads.core.basics import Note, Score

import math

__author__ = "Anirudh Subramanian"

def tempo_curve(score: Score, format: str | None=None) -> list[float | None] | list[tuple[float, float]] | None:
    """
    Calculates the tempo curve for a score based on the onsets of its
    notes.

    The tempo curve represents the tempo throughout a score, with a
    tempo value calculated for each interonset interval (IOI). These
    values are combined to form a continuous representation of
    how the tempo changes throughout the score.

    Pairs of notes with simultaneous onsets (IOI = 0) are assigned
    the tempo of the preceding nonzero interonset interval, as no
    tempo can be calculated from concurrent onsets.

    The first element of the tempo curve will always be None,
    consistent with the MIDI Toolbox implementation, as a singular
    onset has no inherent tempo. It follows that notes that have
    simultaneous onsets with the first note will also be assigned
    a tempo of None.
        
    Parameters
    ----------
    score : Score
        The score to compute the tempo curve of
    format : str or None, optional
        The format in which the tempo curve is returned. Defaults to
        `None`, which assigns tempos as attributes on notes
    
    Returns
    -------
    list[float | None] | list[tuple[float, float]] | None
        Depends on the `format` parameter:
        
        - `"miditoolbox_compatible"`: A list containing the tempo (in
          BPM) at each note onset. The first element is always
          `None`.
        
        - `"breakpoints"`: A list of `(time, tempo)` tuples marking
          each point at which the tempo changes. Times are in
          seconds, and tempos are in BPM.
        
        - `"attribute"` or None (default): Assigns each tempo as an
          attribute with the label `"tempo"` for each note in the
          score. Returns `None`.
    """

    VALID_FORMATS = ["miditoolbox_compatible", "breakpoints", "attribute"]

    if format is not None and format not in VALID_FORMATS:
        raise ValueError(f"{format} is not a recognized tempocurve return format.")

    score.convert_to_seconds()

    notes = score.list_all(Note)
    note_times = [note.onset for note in notes]

    score.convert_to_quarters()

    if format == "miditoolbox_compatible":
        tempo = []
    if format == "breakpoints":
        breakpoints = []

    prev_note_tempo = None
    prev_note = None
    prev_time = None
    SECONDS_IN_MINUTE = 60

    for (note, time) in zip(notes, note_times):
        # Find the tempo at the current note
        if prev_note is None: # First note in a score has tempo None
            note_tempo = None
        else:
            if math.isclose(time, prev_time, rel_tol=0, abs_tol=0.001):
                note_tempo = prev_note_tempo
            else:
                elapsed_time = time - prev_time
                elapsed_beats = note.onset - prev_note.onset
                note_tempo = (SECONDS_IN_MINUTE / (elapsed_time / elapsed_beats))

        # Record the tempo of the current note
        if format == "miditoolbox_compatible":
            tempo.append(note_tempo)
        elif format == "breakpoints":
            tempo_started = ( # checks for None -> (some tempo)
                prev_note_tempo is None and note_tempo is not None
            )
            tempo_changed = ( # checks for (some tempo) -> (other tempo)
                prev_note_tempo is not None and note_tempo is not None and
                not math.isclose(note_tempo, prev_note_tempo, rel_tol=0, abs_tol=0.001)
            )

            if tempo_started or tempo_changed:
                breakpoints.append((prev_time, note_tempo))
        elif format is None or format == "attribute":
            note.set("tempo", note_tempo)

        prev_note = note
        prev_time = time
        prev_note_tempo = note_tempo

    if format == "miditoolbox_compatible":
        return tempo
    elif format == "breakpoints":
        return breakpoints
    elif format is None or format == "attribute":
        return None
