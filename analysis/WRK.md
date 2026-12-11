# Recovered Cakewalk project: clip-level analysis

The original [Rawi Best Composed.wrk](../historical/Rawi%20Best%20Composed.wrk) (9,879 bytes) was recovered from the author's archive in December 2026. SHA-256: `225a36f82ab9ed73230b55f49b883fc236593c7550a056d92568ea5ab8b9c37c`. The header identifies CAKEWALK version 3.0 of the file format and software string 9.03.660. The parser is artifact-specific, not a general WRK importer. It reads type-49 segments, including one inferred linked segment (12 notes), and checks the complete multiset of (absolute onset tick, pitch, duration, velocity, MIDI channel) against the historical MIDI export. All 487 note records agree at 120 ticks per quarter. Of these, 475 are stored explicitly. There are 27 melodic segments (451 notes) and four lower-register accompaniment segments (36 notes). Non-note events, project settings and timestamp semantics are not validated by the comparison.

## Clip-level matching

Using the original one-based affine formula y=55+[4(s-55+1)+a]_29, enumerate every contiguous source excerpt of a clip's length and infer the additive offset from the first pitch; require exact absolute pitches for the entire clip. Compare relative onsets and durations separately. A clip is counted once even if multiple source positions yield a match.

| Source start (one-based) | Offset | Clip IDs (one-based) | Notes | Exact pitch and relative timing |
|---|---|---|---:|---:|
| 1 | 3 | 1,2 | 48 | 48 |
| 1 | 0 | 3,4 | 48 | 48 |
| 125 | 2 | 5,6 | 24 | 24 |
| 23 or 119 | 11 or 1, respectively | 9,10,16–19 | 72 | 72 |
| 1 | 13 | 11,12 | 48 | 48 |
| 1 | 14 | 13–15 | 69 | 68 |
| 1 | 17 | 20,21 | 46 | 46 |
| Total | | 19 clips | 355 | 354 |

Eleven opening-motif clips contain 259 matching pitches; eight further clips contain 96 matching pitches from interior source positions. The 355 notes represent 78.71% of the melodic track and 72.90% of all note events. The six clips with two valid source/offset pairs are ambiguous, not evidence that both were used. At offset 14, clip 14 starts at tick 7200 with 25 notes; its final note is at tick 8611, inside the time span of clip 15 (starts at 7920). In the merged MIDI order the second opening-motif run begins at note 297 and its 25th pitch occurs 29 ticks earlier than predicted relative to that run. Thus the merged sequence's 25-note match crosses stored clip membership; both 24-note openings are exact in pitch and timing. Relative to clip 14's own start, the final note is 691 ticks later than predicted. The difference does not invalidate the pitch match.

## Remaining material

Eight melodic segments (96 notes) have no full-clip pitch match. They consist of three repeated pitch-and-relative-timing patterns (clip groups 7,8,24,25; 22,23; 26,27). The four accompaniment segments (36 notes) lie partly or wholly below the fixed seed anchor 55, outside the direct map's output register. Searching the unmatched clips over all admissible moduli 12–73 and all nonzero multipliers with the same anchor, using all contiguous forward source excerpts and any offset, finds no additional complete pitch matches. This does not exclude other seed files, changed register anchors, edited motifs, reverse or nonlinear maps, or manual arrangement. The analysis is exploratory and post hoc; repeated clips are not independent observations. It verifies substantial consistency with the historical algorithm, not the complete historical generation process.

A FILESTATS record contains a 32-bit value consistent with Unix time 2007-06-05 18:20:51 UTC; its field semantics have not been independently established. It is not authenticated creation-date evidence.

## Reproduction

```bash
python -m pip install -r requirements.txt
python wrk_analysis.py --directory historical > analysis/wrk_analysis.json
```

See [script](../wrk_analysis.py) and [per-clip results](wrk_analysis.json). The script aborts if the reconstructed note multiset differs from the exported MIDI. Original files are unchanged. No new license is assigned.
