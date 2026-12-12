"""Box around the riser (box_prior.py) on the test photos: the user turns the plate upright (here: the box turned by
the angle of the riser's top edge, ±2 degrees of error) and draws a box hugging the riser (each side 3-12 px outside
it); the strongest straight edge in a band from 3 px outside to 25 px inside each side of the box. "Right" = the four
corners within 2 px (5 px) of the corners judged right by eye. Writes figures/band_*.png.

Usage: python docs/reports/src/riser_edges_2026-12-12/evaluate_box.py [boxes per photo] [margin min] [margin max]
       [clear] [band inside px] [band outside px]      (the memo: 8 3 12 1.0 25 3)
"""
import sys, numpy as np, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate as ev
from edge_fit import Image, corners_from_rough
from box_prior import corners_from_box, Box
rng=np.random.default_rng(0)
STD=(11.0,15.5); GAT=(11.0,10.5)
cases=dict(ev.OWNER); cases['test photo']=(None,[(207.5, 212.0), (543.5, 298.0), (466.5, 624.0), (128.0, 542.0)])
size={'mounted_front':STD,'gating_tilted':GAT,'box, middle left':STD,'box, bottom left':STD,'test photo':GAT}
N=int(sys.argv[1]) if len(sys.argv)>1 else 6
LO,HI=float(sys.argv[2]),float(sys.argv[3])
CLEAR=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
INNER=float(sys.argv[5]) if len(sys.argv)>5 else 0.35
OUTER=float(sys.argv[6]) if len(sys.argv)>6 else 10.0
for name,(file,rough) in cases.items():
    rgb=ev.load(ev.HERE/'photos'/f'{file}.jpg') if file else ev.load(ev.ROOT/'tests'/'data'/'gating_plate_photo.jpg')
    img=Image(rgb); rough=np.array(rough,float)
    ref,_=corners_from_rough(img,rough,inner=0.2) if name=='box, bottom left' else corners_from_rough(img,rough)
    ref=np.roll(ref,-int(np.argmin(ref.sum(axis=1))),axis=0)
    tilt=np.arctan2(*(ref[1]-ref[0])[::-1])   # angle of the top edge: what the user turns the photo by
    res=[]; t=time.time()
    for k in range(N):
        a=tilt+np.radians(rng.uniform(-2,2))
        b0=Box(0,0,1,1,a); bb=b0.to_box(ref); lo,hi=bb.min(axis=0),bb.max(axis=0)
        m=rng.uniform(LO,HI,4); lo=lo-m[:2]; hi=hi+m[2:]
        centre=ref.mean(axis=0)*0+ (b0.c + ((lo+hi)/2)[0]*b0.e1 + ((lo+hi)/2)[1]*b0.e2)
        box=Box(centre[0],centre[1],hi[0]-lo[0],hi[1]-lo[1],a)
        try:
            c,_=corners_from_box(rgb,box,img=img,clear=CLEAR,inner=INNER,outer=OUTER); c=np.roll(c,-int(np.argmin(c.sum(axis=1))),axis=0)
            res.append(np.linalg.norm(c-ref,axis=1))
        except ValueError: res.append(np.full(4,np.inf)); c=None
        if k==0 and c is not None:
            ev.figure(rgb,c,box.corners(),('band_' if INNER>1 else 'strongest_')+name.replace(', ','_').replace(' ','_'))
    res=np.array(res)
    print(f"band -{OUTER:g}..+{INNER:g}  margin {LO:g}-{HI:g} px  {name:18s} tilt {np.degrees(tilt):5.1f}°  right within 2 px / 5 px: {np.mean(np.all(res<2,axis=1)):.0%} / {np.mean(np.all(res<5,axis=1)):.0%}  median {np.round(np.median(res,axis=0),1)}  {(time.time()-t)/N:.1f} s/box", flush=True)
