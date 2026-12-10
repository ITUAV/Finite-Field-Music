"""Exact forward modular interval matching; exploratory, not proof of attribution.
Usage: python seed_diagnostic_extended.py --directory /path/to/historical
Requires mido. Outputs JSON. Source tracks and merged event order are considered.
"""
import argparse, json, random
from pathlib import Path
from collections import Counter, defaultdict, deque
from math import gcd
import mido

def pitches(track):
    return [m.note for m in track if m.type == 'note_on' and m.velocity > 0 and m.channel != 9]

def streams(path):
    m=mido.MidiFile(path)
    seq={'merged':pitches(mido.merge_tracks(m.tracks))}
    seq.update({f'track{i}':pitches(t) for i,t in enumerate(m.tracks) if pitches(t)})
    return seq

def intervals(s,p):
    return bytes((b-a)%p for a,b in zip(s,s[1:]))

def search(source,target,moduli):
    # Match runs of L-1 adjacent modular intervals for L consecutive notes.
    best={'notes':1}; bestlen=0
    for p in moduli:
        t=intervals(target,p)
        indexes={}
        def windows(n):
            if n not in indexes:
                indexes[n]={t[i:i+n]:i for i in range(len(t)-n+1)}
            return indexes[n]
        for name,s in source.items():
            dx=intervals(s,p)
            for k in range(1,p): # includes nonunits; excludes trivial constant multiplier
                tr=bytes((k*j)%p for j in range(p))+bytes(256-p)
                v=dx.translate(tr)
                n=bestlen+1
                if n>len(v) or n>len(t): continue
                lookup=windows(n)
                for i in range(len(v)-n+1):
                    segment=v[i:i+n]
                    if len(segment)!=n or segment not in lookup: continue
                    # Extend using exact windows so every target alignment is considered.
                    while n<=min(len(v)-i,len(t)) and v[i:i+n] in windows(n):
                        bestlen=n
                        j=windows(n)[v[i:i+n]]
                        best=dict(notes=n+1,p=p,k=k,gcd=gcd(p,k),source_order=name,source_index=i,target_index=j)
                        n+=1
                    lookup=windows(n)
    return best

def shuffle_blocks(target,rng,block=8):
    chunks=[target[i:i+block] for i in range(0,len(target),block)]
    rng.shuffle(chunks)
    return [n for c in chunks for n in c]

def threshold_controls(source, controls, moduli, notes):
    """Count controls reaching the observed run length anywhere in full search.
    Exact interval windows are precomputed per modulus; duplicate streams removed.
    """
    n=notes-1; hits=set()
    sequences={tuple(v) for v in source.values()}
    for p in moduli:
        words=set()
        for seq in sequences:
            dx=intervals(seq,p)
            for k in range(1,p):
                v=dx.translate(bytes((k*j)%p for j in range(p))+bytes(256-p))
                words.update(v[i:i+n] for i in range(len(v)-n+1))
        for idx,ct in enumerate(controls):
            if idx in hits: continue
            dy=intervals(ct,p)
            if any(dy[i:i+n] in words for i in range(len(dy)-n+1)):
                hits.add(idx)
    return len(hits)

def note_events(path):
    """Merged note-on order with FIFO matched note durations in ticks."""
    m=mido.MidiFile(path); active=defaultdict(deque); notes=[]; tick=0
    for msg in mido.merge_tracks(m.tracks):
        tick+=msg.time
        if msg.type not in ('note_on','note_off') or msg.channel==9: continue
        key=(msg.channel,msg.note)
        if msg.type=='note_on' and msg.velocity:
            active[key].append(len(notes)); notes.append([msg.note,tick,None])
        elif active[key]:
            idx=active[key].popleft(); notes[idx][2]=tick-notes[idx][1]
    return notes

def metadata(path):
    m=mido.MidiFile(path); s=pitches(mido.merge_tracks(m.tracks)); counts=Counter(s)
    return dict(notes=len(s),distinct_pitches=len(counts),pitch_min=min(s),pitch_max=max(s),duration_s=round(m.length,6),midi_type=m.type,ticks_per_beat=m.ticks_per_beat,metadata=[str(x) for t in m.tracks for x in t if x.is_meta and x.type in ('track_name','text','copyright','key_signature','time_signature')])

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--directory',type=Path,default=Path(__file__).parent); args=parser.parse_args()
    target=streams(args.directory/'Rawi Best Composed.mid')['merged']; out={}
    for name in ('Shubert.mid','ship wreck.mid'):
        path=args.directory/name; source=streams(path)
        observed=search(source,target,range(12,128)); p12=search(source,target,[12]);
        # Conditional control at p=12, not adjusted for choosing modulus after search.
        rng=random.Random(42); shuffled=[shuffle_blocks(target,rng) for _ in range(100)]
        controls=[search(source,ct,[12])['notes'] for ct in shuffled]
        out[name]=dict(metadata=metadata(path),all_moduli=observed,p12=p12,block_length=8,rng_seed=42,controls_at_least_observed_p12=sum(x>=p12['notes'] for x in controls),controls_distribution=dict(sorted(Counter(controls).items())))
        if name=='ship wreck.mid':
            out[name]['controls_at_least_observed_all_moduli']=threshold_controls(source,shuffled,range(12,128),observed['notes'])
            assert observed['source_order']=='merged'
            p,k,i,j,n=(observed[key] for key in ('p','k','source_index','target_index','notes'))
            b=min(source['merged']); x=source['merged'][i:i+n]; y=target[j:j+n]
            a=(y[0]-b-k*(x[0]-b+1))%p
            generated=[b+(k*(v-b+1)+a)%p for v in x]
            sx=note_events(path)[i:i+n]; ty=note_events(args.directory/'Rawi Best Composed.mid')[j:j+n]
            out[name]['absolute_match']=dict(b=b,a=a,source_pitches=x,target_pitches=y,generated_pitches=generated,exact_pitch_matches=sum(u==v for u,v in zip(generated,y)),equal_tick_durations=sum(u[2]==v[2] and u[2] is not None for u,v in zip(sx,ty)),source_durations_ticks=[v[2] for v in sx],target_durations_ticks=[v[2] for v in ty])
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
