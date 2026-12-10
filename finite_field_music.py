"""Modular Arithmetic Music: modern reconstruction of Mohammed Al-Rawi's 2007 method.
The row transform matches the surviving MATLAB pitch/beat calculation. MIDI
export is a new event-based realization, not a reconstruction of missing helpers.
"""
import argparse
from collections import Counter
from math import gcd, isqrt
from functools import lru_cache
from pathlib import Path


def prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


def units(p):
    """Invertible residue multipliers modulo any integer p >= 2."""
    if not isinstance(p, int) or p < 2:
        raise ValueError('Require integer modulus p >= 2')
    return tuple(k for k in range(1, p) if gcd(k, p) == 1)


@lru_cache(maxsize=256)
def power_is_permutation(p, r):
    """Exact test on the entire residue ring, including nonunits and zero."""
    if p < 2 or r < 1:
        return False
    if r == 1:
        return True
    if prime(p):
        return gcd(r, p - 1) == 1
    return len({pow(x, r, p) for x in range(p)}) == p


def validate(p, k, r=1, allow_nonbijective=False):
    if not all(isinstance(v, int) for v in (p, k, r)) or p < 2 or r < 1:
        raise ValueError('Require integer p >= 2, integer k and integer r >= 1')
    if not allow_nonbijective and (gcd(k, p) != 1 or not power_is_permutation(p, r)):
        raise ValueError('Map is not bijective on the residue ring; use a unit multiplier and a permutation power')


def mapping(pitches, p=31, k=11, a=0, r=1, legacy=True, strict=True, allow_nonbijective=False):
    """Return a pitch dictionary; legacy=True retains the original +1 shift."""
    if not isinstance(a, int):
        raise ValueError('Offset must be an integer')
    if not isinstance(p, int) or not 2 <= p <= 128:
        raise ValueError('MIDI modulus must be an integer in 2..128')
    validate(p, k, r, allow_nonbijective)
    if not pitches or any(not isinstance(n, int) or not 0 <= n <= 127 for n in pitches):
        raise ValueError('Need nonempty integer MIDI pitches in 0..127')
    b = min(pitches)
    if b + p - 1 > 127:
        raise ValueError('Modular register extends beyond MIDI pitch 127')
    if strict and max(pitches) - b >= p:
        raise ValueError('Seed exceeds modular width; choose a larger modulus or explicitly allow folding')
    return {n: b + (k * pow(n - b + int(legacy), r, p) + a) % p for n in set(pitches)}


def transform_rows(rows, p=31, k=11, offsets=None, r=1, legacy=True, reverse=False, allow_nonbijective=False):
    """(beat,pitch) rows, historical offset order; allow historical modulo folding."""
    rows = list(rows)
    pitches = [n for _, n in rows]
    offsets = list(range(p) if offsets is None else offsets)
    if not offsets or not pitches:
        raise ValueError('Require nonempty rows and offsets')
    out = []
    for a in offsets:
        mp = mapping(pitches, p, k, a, r, legacy, strict=False, allow_nonbijective=allow_nonbijective)
        out.extend((beat, mp[n]) for beat, n in rows)
    if reverse:
        out = [(beat, pitch) for (beat, _), (_, pitch) in zip(out, reversed(out))]
    return out


def check_folded_notes(mid, mp):
    """Reject ambiguous overlapping note lifetimes after a many-to-one map."""
    import mido
    active = {}
    for msg in mido.merge_tracks(mid.tracks):
        if msg.type not in ('note_on', 'note_off') or msg.channel == 9:
            continue
        key = (msg.channel, mp[msg.note])
        if msg.type == 'note_on' and msg.velocity:
            if key in active:
                raise ValueError('Folding creates overlapping same-channel pitches; use a larger modulus or row mode')
            active[key] = msg.note
        else:
            if active.get(key) != msg.note:
                raise ValueError('Unmatched note-off in folded MIDI')
            del active[key]
    if active:
        raise ValueError('Unclosed note in folded MIDI')


def transform_midi(source, destination, p=31, k=11, offsets=None, r=1, legacy=True,
                   allow_folding=False, allow_nonbijective=False):
    """Repeat MIDI tracks in synchronized blocks; map note-on/off and poly pressure.
    Keep timing, channel, velocity, percussion and non-pitch events. Remove stale
    key signatures. Reset default tempo at each block; seed should initialize its
    own channel/controller state. Folding is opt-in; ambiguous overlapping
    same-channel pitches are rejected. Nonbijective maps are also opt-in.
    """
    import mido
    mid = mido.MidiFile(source)
    if mid.type not in (0, 1) or mid.ticks_per_beat <= 0:
        raise ValueError('Only synchronous PPQN MIDI type 0/1 supported')
    pitches = [m.note for tr in mid.tracks for m in tr
               if m.type == 'note_on' and m.velocity and m.channel != 9]
    offsets = list(range(p) if offsets is None else offsets)
    if not offsets:
        raise ValueError('Select at least one offset')
    maps = [mapping(pitches, p, k, a, r, legacy, strict=not allow_folding,
                    allow_nonbijective=allow_nonbijective) for a in offsets]
    for mp in maps:
        if len(set(mp.values())) != len(mp):
            if not allow_folding:
                raise ValueError('Pitch collisions require explicit allow_folding')
            check_folded_notes(mid, mp)
    span = max(sum(m.time for m in tr) for tr in mid.tracks)
    if span <= 0:
        raise ValueError('Seed must have positive duration')
    result = mido.MidiFile(type=mid.type, ticks_per_beat=mid.ticks_per_beat)
    for ti, tr in enumerate(mid.tracks):
        target = mido.MidiTrack()
        result.tracks.append(target)
        last = 0
        for j, mp in enumerate(maps):
            tick = j * span
            if ti == 0:
                target.append(mido.MetaMessage('set_tempo', tempo=500000, time=tick-last))
                last = tick
            for msg in tr:
                tick += msg.time
                if msg.type in ('end_of_track', 'key_signature'):
                    continue
                if msg.type in ('note_on', 'note_off', 'polytouch') and msg.channel != 9:
                    if msg.note not in mp:
                        raise ValueError('Unmatched note or poly pressure outside seed pitches')
                    msg = msg.copy(note=mp[msg.note])
                target.append(msg.copy(time=tick-last))
                last = tick
        target.append(mido.MetaMessage('end_of_track', time=len(maps)*span-last))
    result.save(destination)


def demo(destination):
    """Create a new illustrative seed; not the unknown 2007 seed."""
    import mido
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mid.add_track()
    tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(100)))
    for n in [60, 62, 64, 67, 64, 62, 60]:
        tr.append(mido.Message('note_on', note=n, velocity=80))
        tr.append(mido.Message('note_off', note=n, velocity=0, time=240))
    mid.save(destination)


def analyze(source):
    import mido
    mid = mido.MidiFile(source)
    counts, active, onsets = Counter(), Counter(), set()
    tick = peak = 0
    for m in mido.merge_tracks(mid.tracks):
        tick += m.time
        if m.type == 'note_on' and m.velocity:
            counts[m.note] += 1
            onsets.add(tick)
            active[m.channel, m.note] += 1
            peak = max(peak, sum(active.values()))
        elif m.type in ('note_off', 'note_on') and active[m.channel, m.note]:
            active[m.channel, m.note] -= 1
    return dict(duration_s=round(mid.length, 6), format=mid.type,
                ticks_per_beat=mid.ticks_per_beat, notes=sum(counts.values()),
                distinct_onsets=len(onsets), distinct_pitches=len(counts),
                pitch_min=min(counts, default=None), pitch_max=max(counts, default=None),
                peak_polyphony=peak, pitch_histogram=dict(sorted(counts.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    d = sub.add_parser('demo'); d.add_argument('output', type=Path)
    a = sub.add_parser('analyze'); a.add_argument('input', type=Path)
    t = sub.add_parser('transform'); t.add_argument('input', type=Path); t.add_argument('output', type=Path)
    t.add_argument('--p', type=int, default=31); t.add_argument('--k', type=int, default=11)
    t.add_argument('--offset', type=int, action='append', help='Repeat for selected offsets; default all')
    t.add_argument('--power', type=int, default=1)
    t.add_argument('--zero-based', action='store_true')
    t.add_argument('--allow-folding', action='store_true', help='Permit folding only if mapped note lifetimes are unambiguous')
    t.add_argument('--allow-nonbijective', action='store_true', help='Permit non-permutation maps; collisions also require --allow-folding')
    args = parser.parse_args()
    if args.command == 'demo':
        demo(args.output)
    elif args.command == 'analyze':
        import json
        print(json.dumps(analyze(args.input), indent=2))
    else:
        transform_midi(args.input, args.output, args.p, args.k, args.offset, args.power, not args.zero_based,
                       args.allow_folding, args.allow_nonbijective)


if __name__ == '__main__':
    main()
