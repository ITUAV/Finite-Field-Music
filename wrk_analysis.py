"""Read the recovered Cakewalk 3.0 WRK's note segments; not a general WRK reader.
Usage: python wrk_analysis.py --directory historical > analysis/wrk_analysis.json
Requires mido. All segment and source indices in output are one-based.
"""
import argparse
import hashlib
import json
from collections import Counter, defaultdict, deque
from pathlib import Path
import mido


def le(data, pos, size):
    return int.from_bytes(data[pos:pos+size], 'little')


def chunks(data):
    if data[:11] != b'CAKEWALK\x1a\x00\x03':
        raise ValueError('Unsupported WRK header')
    pos = 11
    while pos < len(data):
        kind = data[pos]
        if kind == 255 and pos == len(data)-1:
            return
        if pos+5 > len(data):
            raise ValueError('Truncated chunk header')
        n = le(data, pos+1, 4)
        end = pos+5+n
        if end > len(data):
            raise ValueError('Truncated chunk')
        yield kind, data[pos+5:end]
        pos = end
    raise ValueError('No end marker')


def read_wrk(path):
    data = path.read_bytes()
    clips, definitions = [], {}
    ppq = None
    for kind, q in chunks(data):
        if kind == 10:
            ppq = le(q, 0, 2)
        if kind != 49:
            continue
        track, start, ident = le(q, 0, 2), le(q, 2, 4), le(q, 6, 4)
        if len(q) == 14:
            if ident not in definitions:
                raise ValueError('Unknown linked segment')
            old = definitions[ident]
            notes = [(t-old['start']+start, p, d, v, c) for t,p,d,v,c in old['notes']]
            linked = True
        else:
            n = le(q, 35, 4)
            if len(q) != 39+8*n:
                raise ValueError('Unexpected segment structure')
            notes = []
            for i in range(39, len(q), 8):
                t, status, p, v, d = le(q,i,3), q[i+3], q[i+4], q[i+5], le(q,i+6,2)
                if status >> 4 != 9 or not v:
                    raise ValueError('Unsupported event in note segment')
                notes.append((t,p,d,v,status&15))
            linked = False
        clip = dict(id=len(clips)+1, track=track+1, start=start, linked=linked, notes=notes)
        clips.append(clip)
        if not linked:
            definitions[ident] = clip
    return ppq, clips


def read_midi(path):
    mid = mido.MidiFile(path)
    t, notes, active = 0, [], defaultdict(deque)
    for msg in mido.merge_tracks(mid.tracks):
        t += msg.time
        if msg.type == 'note_on' and msg.velocity:
            active[msg.channel,msg.note].append(len(notes))
            notes.append([t,msg.note,None,msg.velocity,msg.channel])
        elif msg.type in ('note_off','note_on'):
            i = active[msg.channel,msg.note].popleft()
            notes[i][2] = t-notes[i][0]
    if any(active.values()):
        raise ValueError('Unclosed MIDI note')
    return mid.ticks_per_beat, [tuple(n) for n in notes]


def find_matches(notes, source, p=29, k=4):
    """All full-clip pitch matches, with independently evaluated relative timing."""
    b = min(n[1] for n in source)
    out = []
    for j in range(len(source)-len(notes)+1):
        a = (notes[0][1]-b-k*(source[j][1]-b+1))%p
        sub = source[j:j+len(notes)]
        if all(y[1] == b+(k*(s[1]-b+1)+a)%p for s,y in zip(sub,notes)):
            exact = sum(y[0]-notes[0][0] == s[0]-sub[0][0] and y[2] == s[2] for s,y in zip(sub,notes))
            out.append(dict(source_start=j+1,offset=a,timing_matches=exact))
    return out


def analyze(directory):
    wrk = directory/'Rawi Best Composed.wrk'
    ppq, clips = read_wrk(wrk)
    mppq, target = read_midi(directory/'Rawi Best Composed.mid')
    sppq, source = read_midi(directory/'ship wreck.mid')
    if ppq != mppq or ppq != sppq:
        raise ValueError('Different tick resolutions')
    restored = [n for c in clips for n in c['notes']]
    # Compare multisets rather than simultaneous event ordering.
    if Counter(restored) != Counter(target):
        raise ValueError(f'WRK/MIDI mismatch: {Counter(restored)-Counter(target)} / {Counter(target)-Counter(restored)}')
    b = min(n[1] for n in source)
    groups = defaultdict(list)
    for c in clips:
        notes = c['notes']
        c['matches'] = find_matches(notes, source)
        c['note_count'] = len(notes)
        groups[(c['track'], tuple((t-notes[0][0],p,d) for t,p,d,v,ch in notes))].append(c['id'])
        if not c['matches']:
            # Search all admissible moduli in the original fixed register.
            alternatives = []
            if min(n[1] for n in notes) >= b:
                for p in range(12, 129-b):
                    if max(n[1] for n in notes) >= b+p:
                        continue
                    for k in range(1,p):
                        alternatives.extend(dict(p=p,k=k,**m) for m in find_matches(notes,source,p,k))
            c['other_affine_matches'] = alternatives
    matched = [c for c in clips if c['matches']]
    opening = [c for c in matched if any(m['source_start']==1 for m in c['matches'])]
    summary = dict(matched_clips=len(matched), matched_notes=sum(c['note_count'] for c in matched),
                   timing_matches=sum(max(m['timing_matches'] for m in c['matches']) for c in matched),
                   opening_clips=len(opening), opening_notes=sum(c['note_count'] for c in opening),
                   unmatched_clips=[c['id'] for c in clips if not c['matches']],
                   repeated_clip_groups=[v for v in groups.values() if len(v)>1])
    for c in clips:
        del c['notes']
    return dict(wrk_sha256=hashlib.sha256(wrk.read_bytes()).hexdigest(), ticks_per_quarter=ppq,
                midi_note_multiset_exact=True, total_notes=len(restored),
                track_notes=dict(sorted(Counter(c['track'] for c in clips for n in range(c['note_count'])).items())),
                summary=summary, clips=clips)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path('historical'))
    args=parser.parse_args()
    print(json.dumps(analyze(args.directory),indent=2))
