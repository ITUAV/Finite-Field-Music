# Modular Arithmetic Music (MAM)

The 2007 MATLAB source is preserved unchanged. The author tentatively recalls experimenting with p=15, k=1, MaxBeat=0.5 and ReverseAll=false, possibly to increase pitch recurrence. These recollections suggest parameter exploration beyond prime moduli; they are not independently established historical records. The surviving source uses p=31,k=11. MAM is the overarching framework; FFM denotes its prime-field specialization and GFFM is retained as a compatibility module name. The repository has been renamed to https://github.com/ITUAV/modular-arithmetic-music; legacy Python names remain supported.

## Parameters and mathematical scope

The historical pitch mapping is y=b+[k(s-b+1)+a]_p, where b=min(s). Any integer modulus p>=2 defines a residue ring; it is a field exactly when p is prime. For direct MIDI output, p<=128-b. Multipliers and offsets are interpreted modulo p. An affine map is bijective iff gcd(k,p)=1, and the number of invertible affine maps is p*phi(p), e.g. 120 for p=15 and 930 for p=31. Nonunit multipliers are also meaningful for pitch compression, but they discard information. The full additive sweep distributes each seed position once over all p residues even when the underlying map is not injective. For powers r>=1, the prime-field condition is gcd(r,p-1)=1; composite rings require checking the power map on ALL residues, not just units. The software tests this exactly. For example, r=3 permutes Z/15Z, but r=5 does not permute Z/9Z.

MaxBeat initializes the matrix but both columns are overwritten in the surviving MATLAB code. ReverseAll reverses only pitch rows, not their beats. The modern row API preserves this distinction. Neither the original MIDI helpers nor exact historical parameter ranges are recovered.

## Controlled pitch recurrence

See [the mathematical derivation, Schubert results and reproducible analysis](analysis/README.md). For fixed a, pitches collide iff p/gcd(k,p) divides their difference. A unit multiplier can still produce folding when the seed exceeds the modular width. Prime moduli can fold too; composite moduli additionally allow nonzero nonunits. The full offset sweep remains globally uniform. Musical appeal is an open experimental hypothesis.

## Python usage

```bash
python -m pip install -r requirements.txt
python modular_music.py demo seed.mid
python modular_music.py transform seed.mid modular15.mid --p 15 --k 1
python modular_music.py transform seed.mid modular_power.mid --p 15 --k 1 --power 3 --offset 0
python modular_music.py transform historical/Shubert.mid schubert54.mid --p 54 --k 5 --offset 0
python -m unittest -v
```

The previous CLI and module names continue to work. All 16 tests passed locally, including three new recurrence tests. Run `python run_recurrence.py` to regenerate the fixed-offset symbolic analysis. The seven-note p=15 sweep produces 105 notes over 31.5 s, each of the 15 pitches occurring seven times. The Schubert seed spans 53 semitones, so p=54 is the minimum contiguous modular width (p=59 if prime). A p=54, k=5, a=0 variation retains 1,451 notes, 858 onset ticks, 47 distinct pitches, peak polyphony seven and 162.631438 s duration. This is a feasibility demonstration, not a listening comparison.

MIDI mode defaults to bijections and rejects seed spans >=p. For intentional folding, use --allow-folding; if mapped notes overlap ambiguously on the same channel, the exporter rejects the result. The check concerns note-on/off lifetimes, not sustain-pedal acoustics. Nonbijective maps require --allow-nonbijective; actual pitch collisions additionally require --allow-folding. Row mode allows folding and optional pitch-only reversal. GFFM's ranking and phrase optimization now support composite rings, enumerate unit multipliers by default and use admissible permutation powers (default r=1). QuadraticField remains a genuine prime extension field, not arithmetic modulo p^2.

## Hybrid AI music generation

MAM could complement platforms such as Suno by providing low-cost deterministic symbolic variations of motifs before arrangement, harmonization and audio generation. A one-click interface could expose user-selected parameters or automatic candidate ranking, returning selected MIDI or rendered audio where supported. The same mechanism could generate structured alternatives for AI-based selection. Fixed affine mapping is O(N) for N notes and B selected offsets cost O(BN), for bounded MIDI integers; ranking, synthesis and neural inference have additional costs. No direct integration with any commercial platform, perceptual superiority, or end-to-end computational savings is claimed. These are future research and engineering questions.

