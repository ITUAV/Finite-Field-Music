"""Diagnostic for possible historical seed attribution; not a statistical test."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import mido
from finite_field_music import analyze


def pitches(track):
    return [m.note for m in track if m.type=='note_on' and m.velocity and m.channel!=9]


def longest(source,target,primes=(31,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109,113,127)):
    """Longest exact forward modular interval run, over all nonzero k and alignments.
    Uses event order in merged/individual tracks; ignores onset and durations.
    Offset and register origin cancel; p=31 results are residue-only diagnostics.
    """
    s=mido.MidiFile(source); y=pitches(mido.merge_tracks(mido.MidiFile(target).tracks))
    seqs={'merged':pitches(mido.merge_tracks(s.tracks))}
    seqs.update({f'track{i}':pitches(t) for i,t in enumerate(s.tracks) if pitches(t)})
    results=[]
    for p in primes:
        dy=[(b-a)%p for a,b in zip(y,y[1:])]; target_idx=defaultdict(list)
        for j in range(len(dy)-1): target_idx[tuple(dy[j:j+2])].append(j)
        best=(0,'',0,0,0)
        for name,x in seqs.items():
            dx=[(b-a)%p for a,b in zip(x,x[1:])]
            for k in range(1,p):
                v=[k*d%p for d in dx]
                for i in range(len(v)-1):
                    for j in target_idx.get(tuple(v[i:i+2]),()):
                        n=2
                        while i+n<len(v) and j+n<len(dy) and v[i+n]==dy[j+n]: n+=1
                        if n+1>best[0]: best=(n+1,name,k,i,j)
        results.append(dict(p=p,notes=best[0],source_order=best[1],k=best[2],source_index=best[3],target_index=best[4]))
    return results


if __name__=='__main__':
    root=Path(__file__).parent/'historical'
    s=root/'Shubert.mid'; t=root/'Rawi Best Composed.mid'
    print(json.dumps(dict(seed_sha256=hashlib.sha256(s.read_bytes()).hexdigest(), seed=analyze(s), target=analyze(t),runs=longest(s,t)),indent=2))
