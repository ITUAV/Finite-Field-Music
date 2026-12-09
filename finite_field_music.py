"""Finite-Field Music: modern reconstruction of Mohammed Al-Rawi's 2007 method.
The row transform matches the surviving MATLAB pitch/beat calculation. MIDI
export is a new event-based realization, not a reconstruction of missing helpers.
"""
import argparse
from collections import Counter
from math import gcd, isqrt
from pathlib import Path


def prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


def validate(p, k, r=1):
    if not prime(p) or not 1 <= k < p or r < 1 or gcd(r, p - 1) != 1:
        raise ValueError('Require prime p, 1 <= k < p, r >= 1, gcd(r,p-1)=1')


def mapping(pitches, p=31, k=11, a=0, r=1, legacy=True, strict=True):
    """Return a pitch dictionary; legacy=True retains the original +1 shift."""
    validate(p, k, r)
    if not pitches or any(not isinstance(n, int) or not 0 <= n <= 127 for n in pitches):
        raise ValueError('Need nonempty integer MIDI pitches in 0..127')
    b = min(pitches)
    if b + p - 1 > 127:
        raise ValueError('Field extends beyond MIDI pitch 127')
    if strict and max(pitches) - b >= p:
        raise ValueError('Seed exceeds field width; choose a larger prime')
    return {n: b + (k * pow(n - b + int(legacy), r, p) + a) % p for n in set(pitches)}


def transform_rows(rows, p=31, k=11, offsets=None, r=1, legacy=True, reverse=False):
    """(beat,pitch) rows, historical offset order; allow historical modulo folding."""
    rows = list(rows)
    pitches = [n for _, n in rows]
    offsets = range(p) if offsets is None else list(offsets)
    out = []
    for a in offsets:
        mp = mapping(pitches, p, k, a, r, legacy, strict=False)
        out.extend((beat, mp[n]) for beat, n in rows)
    if reverse:
        out = [(beat, pitch) for (beat, _), (_, pitch) in zip(out, reversed(out))]
    return out


def transform_midi(source, destination, p=31, k=11, offsets=None, r=1, legacy=True):
    """Repeat MIDI tracks in synchronized blocks; map note-on/off and poly pressure.
    Keep timing, channel, velocity, percussion and non-pitch events. Remove stale
    key signatures. Reset default tempo at each block; seed should initialize its
    own channel/controller state. Reject register collisions in MIDI mode.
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
    maps = [mapping(pitches, p, k, a, r, legacy) for a in offsets]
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
    args = parser.parse_args()
    if args.command == 'demo':
        demo(args.output)
    elif args.command == 'analyze':
        import json
        print(json.dumps(analyze(args.input), indent=2))
    else:
        transform_midi(args.input, args.output, args.p, args.k, args.offset, args.power, not args.zero_based)


if __name__ == '__main__':
    main()
