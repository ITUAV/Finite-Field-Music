# Historical material

- [FiniteFieldMusic.m](FiniteFieldMusic.m): original MATLAB source, with an author-supplied header dated May 26, 2007.
- [Rawi Best Composed.mid](Rawi%20Best%20Composed.mid): historical algorithmic music example by Mohammed Al-Rawi.
- [Shubert.mid](Shubert.mid): recovered candidate seed, with original filename and binary contents preserved. Likely Franz Schubert, *Ungarische Melodie*, D.817 (1824). The [Mutopia Project edition 758](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=758), maintained by Felix Braun, is listed as public domain and dated May 8, 2006, typeset with LilyPond 2.8.1. The recovered MIDI embeds matching software and date metadata, but byte-for-byte equivalence to the Mutopia download has not been independently established.

SHA-256 of archived Shubert.mid: `41f967af6fa4bf21792e9633114d27dbe8c4a605d805ceef1e07fd4fbe0d5e89`.

This is a candidate seed, not a confirmed source of Rawi Best Composed. See [GFFM.md](../GFFM.md) for the diagnostic and reproducible experiments. The historical dates recorded in these files are not independently authenticated timestamps.

The author relocated to Portugal in 2008 and subsequently pursued other research directions. The recalled p=15,k=1 experiment and its possible pitch-recurrence motivation are tentative; the archived code itself specifies p=31,k=11. See the [recurrence analysis](../analysis/README.md) for a modern mathematical explanation and symbolic experiment.

## Recovered active default input (December 10, 2026)

[ship wreck.mid](ship%20wreck.mid) is preserved byte-for-byte from the author's recovered archive. It is the active default input in the 2007 MATLAB source; the Schubert path is commented out. SHA-256: `a9b47fb3854fc8454a989ff77b847585d40de87892d2c3967c2102a6cb951a67`. Composer and MIDI edition provenance are unverified; no license or composer attribution is asserted. The author's recollection of Bach is tentative.

The extended diagnostic searches moduli 12–127, including composites, and all nonzero multipliers. With p=29, k=4, b=55 and a=14, it reproduces the first 25 source notes at target note 297 (one-based), including all absolute pitches and tick durations. None of 100 block-shuffled target controls reached this match length across the full search. The nine-note Schubert match at p=12 was reached or exceeded by 51 of 100 controls at that modulus. This supports a possible source relationship for ship wreck.mid, not definitive attribution or reconstruction of the entire piece. Schubert remains the evaluation seed in the other experiments.

From the repository root, reproduce with:

```bash
python -m pip install -r requirements.txt
python seed_diagnostic_extended.py --directory historical > analysis/seed_diagnostic_extended.json
```

See the [extended diagnostic](../seed_diagnostic_extended.py) and [full JSON results](../analysis/seed_diagnostic_extended.json). JSON indices are zero-based. The earlier diagnostic remains available for historical continuity.

## Recovered Cakewalk project (December 11, 2026)

[Rawi Best Composed.wrk](Rawi%20Best%20Composed.wrk) is archived byte-for-byte; SHA-256: `225a36f82ab9ed73230b55f49b883fc236593c7550a056d92568ea5ab8b9c37c`. An artifact-specific parser recovers all 487 note records across 31 segments, exactly matching the historical MIDI export. The [clip-level investigation](../analysis/WRK.md) finds 355 pitches (354 also with exact relative timing) in 19 segments using the same p=29,k=4 affine family. The date metadata remains tentative; no authenticated creation timestamp or complete reconstruction of the algorithmic workflow is claimed.
