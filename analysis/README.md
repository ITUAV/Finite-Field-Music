# Controlled pitch recurrence through modular arithmetic

**Mohammed Al-Rawi | December 2026 | Reproducible symbolic experiment**

## Historical motivation

After relocating to Portugal in 2008, the author pursued new research directions, leaving much of the earlier research in Jordan behind. Nearly two decades later, the author tentatively recalls experimenting with smaller and composite moduli, including p=15 and k=1, possibly to increase pitch recurrence and reduce melodic complexity. This is a retrospective recollection, not a contemporaneous experiment log. The surviving MATLAB source actually specifies p=31 and k=11 and remains unchanged. The exact historical parameter ranges and motivation are not independently established.

## Mathematical explanation

Both prime and composite moduli yield deterministic output. For the historical affine map on a MIDI seed pitch s,

$$y(s)=b+[k(s-b+1)+a]_p,$$

where b is the minimum seed pitch and brackets denote the least nonnegative residue, two pitches s_i and s_j collide precisely when

$$k(s_i-s_j)\equiv0\pmod p\quad\Longleftrightarrow\quad \frac{p}{\gcd(k,p)}\mid(s_i-s_j).$$

Writing d=gcd(k,p), the image of the entire residue ring contains p/d distinct residues for a fixed offset. This follows by reducing the divisibility condition by d and observing that k/d is coprime to p/d. An actual seed may occupy fewer than p/d output pitches.

There are two distinct mechanisms:

- **Register folding:** distinct original MIDI pitches congruent modulo p map to the same output even with a unit multiplier. A smaller prime can cause this too.
- **Nonunit compression:** when d>1, distinct residue classes themselves collapse. A composite modulus offers nonzero nonunit multipliers. A prime modulus has no nonzero nonunits (k=0 is the constant-map case for any modulus).

For p=15, k=1 remains invertible on Z/15Z; any additional recurrence comes from embedding/folding rather than compositeness alone. For k=3 and k=5, the maximum fixed-offset vocabulary is five and three pitches. Unit multipliers k=1 and k=7 yield the same equality classes, even if intervals and actual pitch values differ.

For an N-note seed, a complete sweep over all p additive offsets still contains pN pitch entries, each of the p output pitches appearing N times, independent of k. Thus compression applies within fixed-offset blocks, not to the total histogram of the complete sweep. The ordering and local recurrence can still differ.

Example (zero-based residues, a=0): inputs 0,5,10,15,20,25 map to 0,5,10,15,20,25 for p=31,k=1; 0,5,10,0,5,10 for p=15,k=1; 0,0,0,0,0,0 for p=15,k=3; and 0,10,5,0,10,5 for p=15,k=5. The seed occupies only a subset of the full residue ring, so these observed counts need not equal the maximum p/d.

## Experiment on the recovered Schubert candidate

The archived [Shubert.mid](../historical/Shubert.mid) contains 1,451 pitched positive-velocity note-on events, with 47 distinct MIDI pitches. See the [historical provenance](../historical/README.md); the seed attribution is tentative. The analysis applies the historical +1 normalization and offset a=0, using the global minimum pitch. It works on symbolic pitch lists, not on rendered or exported polyphonic MIDI. In particular, folding can cause overlapping same-channel pitches that the MIDI exporter will reject.

| Modulus p | Multiplier k | Distinct output pitches | Pitch entropy (bits) | Equal-pitch pair probability | Adjacent equal-pitch rate |
|---:|---:|---:|---:|---:|---:|
| Original | — | 47 | 4.824 | 4.54% | 3.17% |
| 59 | 1 | 47 | 4.824 | 4.54% | 3.17% |
| 31 | 11 | 30 | 4.463 | 5.42% | 3.17% |
| 17 | 1 | 17 | 3.734 | 8.81% | 3.86% |
| **15** | **1** | **15** | **3.739** | **8.12%** | **5.11%** |
| 13 | 1 | 13 | 3.617 | 8.53% | 3.17% |
| 15 | 3 | 5 | 2.203 | 23.18% | 21.26% |
| 15 | 5 | 3 | 1.581 | 33.45% | 37.96% |
| 15 | 7 | 15 | 3.739 | 8.12% | 5.11% |
| 15 | 0 | 1 | 0 | 100% | 100% |

For pitch counts c_j and total N, entropy is -sum_j (c_j/N) log2(c_j/N); the equal-pitch pair probability is sum_j c_j(c_j-1)/(N(N-1)), i.e. two distinct note events drawn uniformly without replacement. Adjacent equal-pitch rate counts equal consecutive positive-velocity pitched note-ons within each track, divided by the total number of within-track adjacent pairs. Tracks are not necessarily individual melodic voices; simultaneous notes appear in event order. All rows retain 1,451 symbolic note entries. CSV fractions are in 0..1, not percentages.

The results demonstrate controlled recurrence. For this seed, p=15,k=3 and k=5 increase recurrence substantially relative to the unit map. But prime p=17,k=1 has a *higher* pair probability than composite p=15,k=1, despite having more distinct pitches. Consequently neither primality nor vocabulary size alone determines recurrence. Smaller pitch vocabularies also do not guarantee more repeated motifs, tonal coherence or listening enjoyment.

## Reproduce

From the repository root:

```bash
python -m pip install -r requirements.txt
python run_recurrence.py
python -m unittest -v
```

The script generates [pitch_recurrence.csv](pitch_recurrence.csv). It also accepts a different MIDI seed and output path; the predefined cases require that the minimum pitch plus the largest modulus minus one fit within the MIDI range. Sixteen tests passed locally on the archived seed, including three added tests for the collision law, the full-offset sweep under nonunit multipliers and the recovered seed results.

## Future musical and AI-assisted evaluation

Controlled pitch recurrence can become a configurable creative parameter alongside interval size, tonal fit and novelty. Test matched-duration, matched-register and matched-instrumentation variants across multiple seeds; separately measure repeated motifs, within-voice recurrence and listener-rated coherence and novelty. Analyze selected-offset outputs separately from full sweeps. For polyphonic export, explicit strategies for note collisions and sustain are needed.

As a prospective lightweight symbolic component of AI music generation, MAM could offer a one-click choice of melodic diversity or recurrence, with a human or AI system selecting among candidates. A single affine transformation requires O(N) arithmetic operations for bounded MIDI pitches. This is not a claim that audio-generation inference, training or end-to-end computational cost is reduced. No commercial integration or perceptual advantage has been demonstrated.
