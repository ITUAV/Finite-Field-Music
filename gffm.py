"""GFFM: generalized modular music (legacy module name), 2026 experimental extensions.
Phrase optimization is a monophonic symbolic model, not a learned musical judge.
"""
from dataclasses import dataclass
from math import gcd, log2
from collections import Counter
from random import Random
from finite_field_music import prime, mapping, units, power_is_permutation


@dataclass(frozen=True)
class Weights:
    leap: float = 1.0
    scale: float = 2.0
    movement: float = 0.1
    repeat: float = 0.25
    boundary: float = 1.0


def metrics(notes, scale=tuple(range(12))):
    if not notes:
        raise ValueError('Empty melody')
    n = len(notes)
    leaps = [abs(b-a) for a,b in zip(notes, notes[1:])]
    return dict(notes=n, pitch_span=max(notes)-min(notes),
                mean_abs_leap=sum(leaps)/max(1,len(leaps)),
                large_leap_fraction=sum(v>12 for v in leaps)/max(1,len(leaps)),
                outside_scale_fraction=sum(x%12 not in scale for x in notes)/n,
                pitch_entropy=-sum(c/n*log2(c/n) for c in Counter(notes).values()),
                adjacent_repeat_fraction=sum(v==0 for v in leaps)/max(1,len(leaps)))


def cost(seed, notes, scale, w):
    if len(seed)!=len(notes) or not notes:
        raise ValueError('Aligned, nonempty sequences required')
    return (w.leap*sum(max(0,abs(b-a)-7) for a,b in zip(notes,notes[1:]))
            +w.scale*sum(n%12 not in scale for n in notes)
            +w.movement*sum(abs(a-b) for a,b in zip(seed,notes))
            +w.repeat*sum(a==b for a,b in zip(notes,notes[1:])))


def candidates(seed, p, powers=(1,), multipliers=None, offsets=None, legacy=True):
    """All specified bijections; global base is min(seed)."""
    multipliers = tuple(units(p) if multipliers is None else multipliers)
    offsets = tuple(range(p) if offsets is None else offsets)
    for r in powers:
        if not power_is_permutation(p,r):
            raise ValueError('Power is not a permutation of this residue ring')
        for k in multipliers:
            for a in offsets:
                mp = mapping(seed,p,k,a,r,legacy)
                yield (k,a,r),mp


def rank_global(voices, p, scale, powers=(1,), multipliers=None, offsets=None, w=Weights(), limit=5):
    """Rank common maps by summed per-voice cost, avoiding interleaved-voice leaps."""
    seed = [n for voice in voices for n in voice]
    ranked = []
    for params,mp in candidates(seed,p,powers,multipliers,offsets):
        score = sum(cost(v,[mp[n] for n in v],scale,w) for v in voices if v)
        ranked.append((score,params))
    return sorted(ranked)[:limit]


def optimize_phrases(phrases,p,scale,powers=(1,),multipliers=None,offsets=None,w=Weights(),limit=32):
    """Viterbi-style DP; exact over retained candidates, not over pruned maps.
    Uses one global modular embedding and penalizes excess leaps across boundaries.
    """
    if not phrases or any(not v for v in phrases) or limit<1:
        raise ValueError('Nonempty phrases and positive limit required')
    seed = [n for v in phrases for n in v]
    maps=list(candidates(seed,p,powers,multipliers,offsets))
    if not maps:
        raise ValueError('No candidate maps')
    states=[]
    for v in phrases:
        states.append(sorted((cost(v,y,scale,w),params,y) for params,mp in maps
                             for y in [tuple(mp[n] for n in v)])[:limit])
    scores=[s[0] for s in states[0]]; back=[]
    for before,after in zip(states,states[1:]):
        pairs=[min((scores[i]+q[0]+w.boundary*max(0,abs(q[2][0]-s[2][-1])-7),i)
                   for i,s in enumerate(before)) for q in after]
        scores=[v for v,_ in pairs]; back.append([i for _,i in pairs])
    score,i=min((v,i) for i,v in enumerate(scores)); chosen=[states[-1][i]]
    for j in range(len(back)-1,-1,-1):
        i=back[j][i]; chosen.append(states[j][i])
    chosen.reverse()
    return dict(score=score,parameters=[s[1] for s in chosen],phrases=[list(s[2]) for s in chosen])


def random_mapping(seed,p,rng_seed=42):
    """Seeded random bijection on the same contiguous register."""
    b=min(seed)
    if not isinstance(p,int) or p<2 or max(seed)-b>=p or b+p-1>127:
        raise ValueError('Invalid modular embedding')
    values=list(range(b,b+p)); Random(rng_seed).shuffle(values)
    return {n:values[n-b] for n in set(seed)}


class QuadraticField:
    """GF(p^2) = GF(p)[u]/(u^2-d), odd prime p, d a quadratic nonresidue.
    Pairs encode pitch and quantized rhythm indices, not raw MIDI durations.
    """
    def __init__(self,p):
        if p<3 or not prime(p):
            raise ValueError('Odd prime required')
        self.p=p; self.d=next(d for d in range(1,p) if pow(d,(p-1)//2,p)==p-1)

    def multiply(self,x,y):
        a,b=x; c,e=y; p=self.p
        return ((a*c+self.d*b*e)%p,(a*e+b*c)%p)

    def affine(self,x,k=(1,1),a=(0,0)):
        if tuple(v%self.p for v in k)==(0,0):
            raise ValueError('Nonzero multiplier required')
        z=self.multiply(x,k)
        return tuple((v+w)%self.p for v,w in zip(z,a))


def demo():
    import json
    phrases=[[60,62,64,67,64,62,60],[64,65,67,69,67,65,64],[67,65,64,62,64,62,60]]
    scale=(0,2,4,5,7,9,11)
    result=optimize_phrases(phrases,13,scale,powers=(1,5,7),limit=32)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    demo()
