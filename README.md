# Modular Arithmetic Music (MAM)

**Two research tracks:** FFM-2007 (historical archive) and generalized modular arithmetic music (2026; GFFM compatibility module). **[Current mathematical scope and parameter guide](MAM.md).** See [GFFM: generalized framework, recovered Schubert candidate and preliminary results](GFFM.md).

**Mohammed Al-Rawi | Original research: May 2007 | Reconstruction and extensions: December 2026**

## From electronic dust to new music

While working as an assistant professor in the Department of Computer Science at the University of Jordan, I explored algorithmic music composition using genetic algorithms, neural networks and other optimization techniques. In 2007, I co-supervised Yasmin Quftan al-Majali's M.Sc. thesis, *A Genetic Algorithm Based Music Composition*, with Abdel Latif Abu Dalhoum as main supervisor [1]. Alongside that research, I experimented with number-theoretic transformations of musical notes. In my recollection, the modular arithmetic method produced more musically satisfying results than the genetic-algorithm and neural-network approaches I had tried. This was an informal, subjective observation; no surviving controlled comparison supports a general superiority claim.

After relocating to Portugal in 2008, I pursued new research directions, leaving much of my earlier research in Jordan behind. My recollection of using smaller and composite moduli (including p=15,k=1), perhaps to increase pitch recurrence, is tentative. The surviving code uses p=31,k=11. The MATLAB implementation remained unpublished, buried under the electronic dust of my digital archives (Google Drive) for nearly two decades. The recent emergence of generative AI music, which I use in my artistic work as **Wazzan Rey**, prompted me to revisit this material. I share it now for its historical and theoretical interest and as a starting point for further research in algebraic symbolic music generation. The original method is deterministic, not a trained AI model.

## Repository contents

- `historical/FiniteFieldMusic.m`: original MATLAB source, header dated May 26, 2007; preserved byte-for-byte, including CRLF line endings and obsolete local paths. The date is self-reported in the header, not independently authenticated.
- `historical/Rawi Best Composed.mid`: surviving musical example recalled by the author as generated during the earlier experiments; original seed and exact parameters are unknown.
- `finite_field_music.py`: modern Python reconstruction of the pitch/beat calculation, with an independent MIDI event realization, optional power permutations, demonstration and MIDI analysis.
- `modular_music.py`, `gffm.py`: preferred CLI and generalized modular framework.
- `test_finite_field_music.py`, `test_gffm.py`, `test_modular_music.py`, `test_recurrence.py`: reproducibility checks.
- [Pitch recurrence analysis](analysis/README.md), `run_recurrence.py` and [CSV results](analysis/pitch_recurrence.csv): fixed-offset experiments with prime and composite moduli.
- `requirements.txt`: MIDI dependency.

## Cakewalk project recovery (December 11, 2026)

The recovered [original WRK project](historical/Rawi%20Best%20Composed.wrk) contains 31 segments across two tracks. The [clip-level analysis](analysis/WRK.md) independently reconstructs all 487 note records and identifies 355 melodic notes in 19 segments consistent with a common p=29,k=4 affine map of ship wreck.mid (354 with exact relative timing). Eight further melodic clips and four accompaniment clips remain unmatched under the tested direct model. See [script](wrk_analysis.py) and [results](analysis/wrk_analysis.json).

## The historical algorithm (FFM-2007)

Let `s_i` be a MIDI pitch, `b = min(s)`, `p = 31`, and `k = 11`. The source generates p blocks by sweeping `a = 0,...,p-1`:

$$y_i(a,k)=b+[k(s_i-b+1)+a]_p.$$

Here brackets denote the least nonnegative residue modulo p. Each block copies the seed's second MIDI matrix column (called beat in the source). The `+1` is historical; a zero-based variant replaces it by 0, equivalent to shifting the affine offset by k for the affine case. The optional `ReverseAll` reverses only the concatenated pitches, not the beat column. `readmidi` and `ConvertBeatAndPitchToMiDi` were not recovered; the original MATLAB script is an archive rather than a standalone application.

The modular space describes a bounded interval of consecutive conventional MIDI pitches, not 31 equal divisions of an octave. Unlike Z/12Z (a ring), F_31 is a field. Invertible multipliers modulo 12 are 1, 5, 7 and 11 (inversion is k=11, not the additive offset a). Every nonzero multiplier modulo 31 is invertible. This yields 930 affine maps versus 48 invertible affine maps modulo 12. The surviving source configuration uses k=11, so it actually enumerates 31 maps, not all 930.

### Controlled pitch recurrence

The new [pitch recurrence analysis](analysis/README.md) distinguishes register folding from nonunit compression. Composite moduli admit nonzero nonunit multipliers, but primality alone does not determine recurrence. In the recovered Schubert seed, p=15,k=1 reduces 47 distinct pitches to 15; k=3 and k=5 reduce them to five and three. These are symbolic calculations, not a listening study. The full additive sweep remains globally uniform.

### Mathematical properties

- Inverse: for residues `u` and `v`, `u = k^(-1)(v-a) mod p`. MIDI recovery needs an injective embedding: the sufficient condition is `max(s)-min(s)<p`; direct MIDI realization also requires `b+p-1<=127`.
- Interval structure: `f(u_j)-f(u_i) = k(u_j-u_i) mod p`; the additive offset cancels. Ordinary semitone intervals may change at modular wrap-around. Equal pitches and repeated patterns remain equal at the residue level.
- Coverage: across the full p-offset sweep, each output pitch occurs exactly N times for an N-note seed. Therefore pN notes are produced with a uniform global pitch histogram. A subset of offsets or phrase selection may yield more tonal variety.
- Iteration: 11 has multiplicative order 30 modulo 31. Repeated multiplication cycles through all nonzero field elements, with zero fixed. This is different from the historical additive-offset sweep.
- Cost: O(pN) arithmetic operations for the full sweep, or O(N) for a single offset; the output itself has pN entries.

Worked example: `s=[60,62,64,67,64,62,60]`, p=31, k=11, b=60.

| Offset | Generated MIDI pitches |
|---|---|
| 0 | 71,62,84,86,84,62,71 |
| 1 | 72,63,85,87,85,63,72 |
| 7 | 78,69,60,62,60,69,78 |
| 30 | 70,61,83,85,83,61,70 |

## Historical MIDI analysis

| Property | Observed value |
|---|---:|
| Duration | 68.405 s |
| MIDI type / ticks per quarter | 0 / 120 |
| Tempo / meter metadata | 100 BPM / 3/4 |
| Key signature metadata | C major |
| Positive-velocity note-on events | 487 |
| Distinct onset ticks | 451 |
| Distinct pitches | 33 |
| Pitch range | 38–83 (D2–B5) |
| Maximum active notes | 3 |

The span is 45 semitones, larger than the historical p=31 maximum of 30, and 487 is not divisible by 31. Consequently this file cannot be the unmodified complete direct pitch output of the surviving script if the missing MIDI helpers preserve the generated entries. Other parameters, editing, accompaniment or conversion behavior may explain the discrepancy; none is verified. Do not treat this file as a controlled reproduction or evidence of comparative superiority.

SHA-256 of archived originals:

- MATLAB: `fac7229e75cd67a16d58ce5ea2844013d67dd9d100148950670cabd8e6423400`
- MIDI: `ad135c2e5e91b3694a3c5bdfad632a49dc6f2cf8edabd3227a1248a6cbf9db33`

## Reproduce the experiment

The preferred CLI is `modular_music.py`, supporting prime and composite moduli, including `--p 15 --k 1`. Legacy entry points below remain supported. See [MAM.md](MAM.md) for options, tests and hybrid AI music generation.

Python 3.9+ with mido. Use your own or appropriately licensed seed melodies.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python run_recurrence.py
python finite_field_music.py demo seed.mid
python finite_field_music.py transform seed.mid affine_sweep.mid
python finite_field_music.py transform seed.mid affine_one.mid --offset 0
python finite_field_music.py transform seed.mid nonlinear.mid --power 7 --offset 0
python finite_field_music.py analyze "historical/Rawi Best Composed.mid"
```

The illustrative seed is newly created (seven notes, 100 BPM), not the lost original seed. The full sweep contains 217 notes over 65.1 seconds with each of 31 pitches appearing seven times. MIDI mode transforms note-on/off and polyphonic pressure consistently; it retains MIDI event timing, channels and velocities, leaves percussion unchanged, and removes stale key-signature metadata. It supports synchronized PPQN type 0/1 files; the seed must initialize its own controller/program state and should have well-formed notes. Complex controller state, pitch bends and sysex are not harmonically reinterpreted. The historical row API can reproduce pitch-only reversal and modulo folding; event mode rejects folding by default; explicit folding is available subject to a note-lifetime collision check. Event mode does not implement pitch-only reversal. MIDI export is a new realization, not a reproduction of the lost converters.

## New directions (2026, not part of FFM-2007)

The initial implementations and comparative diagnostic are now documented in [GFFM.md](GFFM.md). `gffm.py`, `seed_investigation.py`, `run_experiments.py` and `test_gffm.py` provide the experimental modules. The original archive is unchanged.

1. Nonlinear power permutations `f(u)=(k*u^r+a) mod p`, with r>=1 and gcd(r,p-1)=1 for prime p; for composite p the power must permute all residues (see MAM.md). For p=31, valid exponents in 1..30 are 1,7,11,13,17,19,23,29. For r=7, the same input interval can yield different modular output intervals depending on starting pitch. This family is implemented in Python.
2. Phrase-wise selection of (p,k,a,r), with a cost combining undesirable leaps, harmonic clashes, tonal fit and continuity across phrase boundaries. Optimize candidate sequences with dynamic programming or evolutionary search.
3. Register-aware realization and voice-leading optimization; distinguish octave displacement from preserving residues modulo p.
4. Joint pitch, rhythm and articulation encodings over vector spaces or extension fields F_(p^m); integer arithmetic modulo p^m is not generally equivalent to a field.
5. Evaluate against ordinary transposition/inversion, composite-modulus affine maps, random permutations and the historical sweep, controlling pitch span, duration and instrumentation. Use symbolic metrics and blinded listening. A preliminary descriptive comparison on one recovered candidate seed is reported in GFFM.md; controlled listening studies remain future work.

## Historical and scholarly context

Affine musical transformations predate this work [2–4], including register-aware representations. Later work explores finite-field sequences and multiplicative music transformations [5–6]. The specific contribution documented here is the historical modular MIDI seed mapping and exhaustive offset procedure, its mathematical properties, and modern reproducibility. No claim of being first to apply affine transformations or finite fields to music is made.

1. Yasmin Quftan al-Majali, *A Genetic Algorithm Based Music Composition*, M.Sc. thesis, Computer Science, University of Jordan, 2007. Main supervisor: Abdel Latif Abu Dalhoum; co-supervisor: Mohammed Al-Rawi. [Catalogue record](https://juc.gov.jo/cgi-bin/koha/opac-detail.pl?biblionumber=1551210) (bibliographic details supplied by the author; catalogue could not be independently retrieved in December 2026).
2. G. B. Mazzola, *Installation for performing all affine transformations for musical composition purposes*, US Patent 4,833,962, 1989. https://patents.google.com/patent/US4833962A/en
3. G. Mazzola, *The Topos of Music*, 2002; chapter on presto. https://doi.org/10.1007/978-3-0348-8141-8_49
4. M. Andreatta et al., *Towards pedagogability of mathematical music theory: Algebraic models and tiling problems in computer-aided composition*, Bridges, 2006. https://archive.bridgesmathart.org/2006/bridges2006-277.html
5. H. M. de Oliveira and R. C. de Oliveira, *Linear Computer-Music through Sequences over Galois Fields*, 2017. https://arxiv.org/abs/1709.06663
6. D. Spector, *Musical Scales and Multiplicative Groups*, Bridges, 2018. https://archive.bridgesmathart.org/2018/bridges2018-387.pdf

**Citation:** Mohammed Al-Rawi, *Modular Arithmetic Music: Register-Aware Algebraic Transformations for Algorithmic Composition*, historical source (2007), reconstructed research repository (2026), https://github.com/ITUAV/modular-arithmetic-music. Manuscript in preparation; no DOI or peer-review status claimed.

No new license is assigned by this reconstruction; code, musical material and publication rights remain subject to the author's choice and any underlying seed rights.
