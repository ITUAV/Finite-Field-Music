"""Reproducible descriptive comparisons; not a listening study."""
import argparse
import json
from pathlib import Path
import mido
from finite_field_music import transform_midi, mapping, analyze
from gffm import metrics, rank_global, random_mapping, optimize_phrases, Weights, cost
from seed_investigation import pitches


def run(seed, out):
    out.mkdir(parents=True,exist_ok=True)
    m=mido.MidiFile(seed); voices=[pitches(t) for t in m.tracks if pitches(t)]
    notes=sum(voices,[]); scale=(1,2,4,6,7,9,11)  # B natural minor
    p=59; ks=[2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,57,58]
    best=rank_global(voices,p,scale,(1,7),ks,limit=1)[0]
    nonlinear=rank_global(voices,p,scale,(7,),ks,limit=1)[0]
    nonisometric=rank_global(voices,p,scale,(1,),[k for k in ks if k!=p-1],limit=1)[0]
    cases={'identity':{n:n for n in notes},'affine_11_0':mapping(notes,p,11,0),
           'power_7':mapping(notes,p,11,0,7),'random_bijection_42':random_mapping(notes,p),
           'ranked_global':mapping(notes,p,*best[1]),
           'ranked_nonlinear':mapping(notes,p,*nonlinear[1]),
           'ranked_nonisometric_affine':mapping(notes,p,*nonisometric[1])}
    # Summaries are weighted by notes for scale membership and by intervals for leaps.
    results={}
    for name,mp in cases.items():
        ys=[[mp[n] for n in v] for v in voices]
        ms=[metrics(y,scale) for y in ys]; den=sum(len(y)-1 for y in ys)
        results[name]=dict(mean_abs_leap=sum(z['mean_abs_leap']*(len(y)-1) for z,y in zip(ms,ys))/den,
                           large_leap_fraction=sum(z['large_leap_fraction']*(len(y)-1) for z,y in zip(ms,ys))/den,
                           outside_scale_fraction=sum(z['outside_scale_fraction']*len(y) for z,y in zip(ms,ys))/len(notes),
                           cost=sum(cost(v,y,scale,Weights()) for v,y in zip(voices,ys)),
                           changed_fraction=sum(mp[n]!=n for n in notes)/len(notes))
    for name,params in [('affine_11_0',(11,0,1)),('power_7',(11,0,7)),('ranked_global',best[1]),('ranked_nonlinear',nonlinear[1]),('ranked_nonisometric_affine',nonisometric[1])]:
        k,a,r=params; dst=out/(name+'.mid'); transform_midi(seed,dst,p,k,[a],r)
        assert analyze(dst)['notes']==analyze(seed)['notes']
        assert abs(analyze(dst)['duration_s']-analyze(seed)['duration_s'])<1e-4
    # Phrase experiment on one selected track's event-ordered pitches only, not a polyphonic score.
    v=voices[0][:96]; phrases=[v[i:i+12] for i in range(0,len(v),12)]
    phrase=optimize_phrases(phrases,59,scale,(1,7),ks,limit=24)
    # Render as a new, equal-duration monophonic sketch; not original rhythm or accompaniment.
    sketch=mido.MidiFile(ticks_per_beat=480); tr=sketch.add_track()
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(100)))
    for n in sum(phrase['phrases'],[]):
        tr.append(mido.Message('note_on',note=n,velocity=75)); tr.append(mido.Message('note_off',note=n,time=240))
    sketch.save(out/'phrase_sketch.mid')
    data=dict(field=p, scale_pitch_classes=scale, selected_multipliers=ks, ranked_parameters=best[1],
              candidate_maps=len(ks)*p*2, ranked_nonlinear_parameters=nonlinear[1], ranked_nonisometric_parameters=nonisometric[1], metrics=results, phrase_demo=phrase)
    (out/'comparison.json').write_text(json.dumps(data,indent=2)+'\n')
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('seed',type=Path); parser.add_argument('out',type=Path)
    args=parser.parse_args(); print(json.dumps(run(args.seed,args.out),indent=2))
