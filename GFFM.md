# Generalized modular arithmetic music (GFFM compatibility module), December 2026

The overarching framework is now [Modular Arithmetic Music (MAM)](MAM.md). Composite moduli are supported in the Python implementation; the earlier Schubert experiment below remains a prime-field experiment.

This experimental extension is separate from the archived FFM-2007 code. It is an algebraic symbolic composition toolkit, not a trained music model. Its purpose is controllable mathematical generation, not a claim of superior musical quality.

## Recovered candidate seed: Schubert

The author recovered `Shubert.mid` in December 2026, recalling Schubert as a possible source. The original source includes a commented `ShubertTest.mid` path. The recovered MIDI embeds GNU LilyPond 2.8.1 and Mon May 8 19:17:54 2006. The likely source is Franz Schubert's *Ungarische Melodie* (Hungarian Melody), D.817, B minor, composed 1824: [Mutopia edition 758](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=758), maintainer Felix Braun, public domain, last updated May 8, 2006, LilyPond 2.8.1. The specific binary has not been verified against the Mutopia download. The recovered file is archived unchanged at [historical/Shubert.mid](historical/Shubert.mid). Its identity as the original 2007 seed is not established. The date is embedded metadata, not authenticated provenance.

| Property | Recovered Schubert | Rawi Best Composed |
|---|---:|---:|
| Duration (s) | 162.631438 | 68.405 |
| MIDI type | 1 | 0 |
| Ticks per quarter | 384 | 120 |
| Note-on count | 1451 | 487 |
| Distinct onset ticks | 858 | 451 |
| Distinct pitches | 47 | 33 |
| Pitch range (MIDI) | 35–88 | 38–83 |
| Maximum active notes | 7 | 3 |
| Key / meter metadata | B minor / 2/4 | C major / 3/4 |

SHA-256 of recovered Shubert.mid: 41f967af6fa4bf21792e9633114d27dbe8c4a605d805ceef1e07fd4fbe0d5e89.

A complete p=31 sweep of this full seed would contain 44981 rows, not 487. Its span is 53 semitones, requiring at least p=54 for a collision-free contiguous modular embedding (p=59 for a prime embedding). A diagnostic compares adjacent pitch intervals modulo p in the merged note-on stream and each individual source track, allowing all forward alignments and all nonzero multipliers. Tested primes: 31, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127. Longest exact match: six notes (p=73 and 89), five for p=31 and 59. This is not a statistical significance test; p=31 is residue-only because the target exceeds the field width. It neither confirms attribution nor rules out edits, different excerpts, voice ordering, nonlinear transformations, or unknown converters.

## Implemented extensions

- Affine and nonlinear power permutations: choose p,k,a,r with a unit multiplier and a power that permutes all residues (gcd(r,p−1)=1 for prime p). Preserve the seed's global register embedding. Full MIDI mode preserves note event timing and velocities but removes stale key signatures.
- Adaptive phrase selection: one global embedding, different maps per symbolic pitch phrase. Dynamic programming minimizes excess leaps, out-of-scale notes, movement from seed, repeats and boundary leaps over retained candidates. Local pruning can discard a globally optimal map. This is not a polyphonic phrase MIDI generator.
- Global ranking: apply a common map across tracks, sum costs across track note sequences (track order is a proxy for voice order, not voice separation). Separate affine and nonlinear rankings avoid an inversion-only result. A seeded random bijection supplies a baseline.
- GF(p²): for odd prime p, pairs (x,t) multiply as (xy+dts,xs+ty) modulo p, with d a quadratic nonresidue. Nonzero affine multipliers permute p² pairs, allowing future pitch and quantized rhythm encoding. No direct duration encoding or joint MIDI realization yet.
- Symbolic evaluation: mean absolute interval, octave-exceeding leap fraction, out-of-scale fraction, pitch entropy, repetition, changed-note fraction, heuristic cost. Weights (leap, scale, movement, repetition, boundary) = (1,2,0.1,0.25,1). These metrics are not a perceptual quality measure.

## Preliminary comparison on the recovered seed

Rank 2,124 maps (18 nonidentity multipliers, 59 offsets, r=1 or 7), with B natural minor as an illustrative tonal target. Exported full MIDI variants retain 1,451 notes and 162.631438 seconds. The random baseline uses a seeded permutation of the same field. One seed only; no claims about perceived quality. The field permits more output pitches than the observed seed; this is not a matched-span benchmark.

| Method (k,a,r) | Mean absolute leap | Leaps >12 | Outside scale | Cost | Changed notes |
|---|---:|---:|---:|---:|---:|
| Identity | 5.91 | 6.56% | 13.78% | 2284.5 | 0% |
| Fixed affine (11,0,1) | 20.12 | 72.88% | 45.97% | 24047.3 | 100% |
| Fixed power (11,0,7) | 22.17 | 63.35% | 50.86% | 27658.3 | 100% |
| Random bijection, seed 42 | 20.41 | 68.81% | 36.18% | 23953.7 | 99.10% |
| Ranked global (58,0,1) | 5.91 | 6.56% | 13.78% | 4741.3 | 94.90% |
| Ranked nonlinear (17,12,7) | 13.69 | 47.48% | 32.94% | 14260.5 | 96.55% |
| Ranked affine excluding ±1 (2,33,1) | 14.83 | 38.99% | 30.32% | 14957.8 | 90.35% |

The best overall map is a reflection in the selected register (inversion); the source itself has the smallest cost. Nonlinear and non-isometric rankings improve the heuristic over fixed maps and the one random baseline, but not over the original. This motivates novelty constraints and listening-based criteria, not claims of superiority.

## Reproduce

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python gffm.py
# The recovered candidate MIDI is included in historical/.
python seed_investigation.py > seed_investigation.json
python run_experiments.py historical/Shubert.mid examples/schubert
```

The experiment generates affine_11_0.mid, power_7.mid, ranked_global.mid, ranked_nonlinear.mid, ranked_nonisometric_affine.mid, phrase_sketch.mid and comparison.json. The phrase sketch uses first-track event-ordered pitches with newly assigned equal durations, not verified monophonic voice separation or original accompaniment.

## Composite moduli and controlled recurrence

A separate [recurrence experiment](analysis/README.md) compares nearby prime and composite widths, unit/nonunit multipliers, pitch entropy and repeat probabilities. Unlike the preceding prime-field ranking experiment, it explicitly allows symbolic folding, and does not claim successful polyphonic MIDI export for folded cases.

## Research roadmap

1. Recover historical readmidi and ConvertBeatAndPitchToMiDi functions, alternative seeds and archived timestamp evidence; deepen prior-art review.
2. Adaptive modulus choices across phrases, explicit register anchors, polyphonic voice separation, counterpoint, octave realization and boundary-aware MIDI export.
3. General permutation polynomials, Möbius maps on the projective line (with explicit infinity encoding), cycle/orbit analysis, affine vector spaces, joint pitch–rhythm–velocity encodings and GF(p^m).
4. Multiobjective novelty/coherence optimization (Pareto selection, genetic algorithms, simulated annealing or learned ranking); prevent collapse to identity/inversion and evaluate against conventional transposition, composite-modulus maps, random permutations and fixed FFM under matched constraints.
5. Multi-seed corpus with documented licenses, listening tests and reproducible statistical analysis.
6. Optional artistic workflow: render the selected symbolic composition to audio for further arrangement/production, including generative music tools. Separate artistic experiments from scientific claims.

No new license is assigned to the author's software or musical work. The likely Mutopia edition is separately listed as public domain. The recovered file is included as a historical candidate; exact binary correspondence with that edition remains unverified.
