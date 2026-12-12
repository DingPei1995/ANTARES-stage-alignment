"""Line pairs (a model edge chosen by the user, then a click near it on the photo) on the gating plate photo of the
tests: 1. how often the first click finds the right edge, per edge; 2. the camera from 4 riser-top lines + 3 back
plate lines (camera_from_lines, then fit_camera). The clicks are simulated around where the hand-clicked camera
(8 points of the tests) puts each edge: the middle of its visible part, ±20 % along (±8 px for the short ones), ±5 px
across. Usage: python docs/reports/src/riser_edges_2026-12-12/line_pairs.py
"""
import sys, numpy as np, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # docs/reports/src/<topic>/ -> repository root
sys.path[:0] = [str(HERE), str(ROOT / 'src')]
from PIL import Image as P
from edge_fit import Image, corners_from_rough
from model_fit import *
from quickalignment.core.geometry import GATING_PLATE as G
from quickalignment.alignment.photo import camera_matrix, reference_points_3d, homography
rgb=np.asarray(P.open(ROOT / 'tests' / 'data' / 'gating_plate_photo.jpg').convert('RGB')); img=Image(rgb)
hand=np.array([(207.5, 212.0), (543.5, 298.0), (466.5, 624.0), (128.0, 542.0)])
two_d,_=corners_from_rough(img,hand)
ref=reference_points_3d(G)[:8]
px=[(207.5, 212.0), (543.5, 298.0), (466.5, 624.0), (128.0, 542.0),(92,203),(617,333),(330,68),(455,80)]
P0=camera_matrix([x for _,x in ref],px)[0]   # stands for where the user sees the edges (click positions only)
E=plate_edges(G)
vis={6:(-7.25,7.75,1.1),7:(9,1.0,1.1),11:(-9,1.0,1.1)}
def click_for(k):
    seg=E[k][1]; mid=np.array(vis[k]) if k in vis else (seg[0]+seg[1])/2
    a,b=project(P0,seg[0]),project(P0,seg[1]); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]])
    along=rng.uniform(-0.2,0.2)*np.linalg.norm(b-a) if k not in vis else rng.uniform(-8,8)
    return project(P0,mid)+u*along+n*rng.uniform(-5,5)

rng = np.random.default_rng(1)
print("1. right at the first click (within 2 deg and 2 px of the hand-clicked camera's edge), 30 clicks each")
for k in (0, 1, 2, 3, 6, 7, 11):
    seg = E[k][1]
    l0 = line_of(P0, seg)
    a, b = project(P0, seg[0]), project(P0, seg[1])
    d0 = (b - a) / np.linalg.norm(b - a)
    ok = 0
    for t in range(30):
        try:
            (s, l), pts = line_pair(img, seg, click_for(k), around=d0 if k >= 4 else None)[:2]
            mid = project(P0, np.array(vis[k]) if k in vis else (seg[0] + seg[1]) / 2)
            ang = np.degrees(np.arccos(min(1, abs(l[:2] @ l0[:2]))))
            ok += (ang < 2 and abs(np.r_[mid, 1] @ l) < 2)
        except ValueError:
            pass
    print(f"   {k:2d} {E[k][0]:16s} {ok}/30")
print("2. camera from 7 line pairs (back plate directions predicted from the riser-top lines)")
rng=np.random.default_rng(0); res=[]; nfail=0
for t in range(30):
    try:
        pairs=[]
        for k in range(4):
            pairs.append(line_pair(img,E[k][1],click_for(k))[:2])
        corners=riser_homography([l for (_,l),_ in pairs])
        H=homography([s[0][:2] for _,s in E[:4]],corners)
        for k in (6,7,11):
            pairs.append(line_pair(img,E[k][1],click_for(k),around=predicted_direction(H,E[k][1]))[:2])
        p=camera_from_lines([pr for pr,_ in pairs])
        p,rmsf=fit_camera(p,[(seg,pts) for (seg,_),pts in pairs])
        cor=np.array([project(p,E[k][1][0]) for k in range(4)])
        res.append((cor,rmsf,p))
    except (ValueError,np.linalg.LinAlgError): nfail+=1
print("success",len(res),"/30")
d=np.array([np.linalg.norm(c-two_d,axis=1) for c,_,_ in res])
print("riser corners vs 2-D edge fit: median",np.median(d,axis=0).round(1),"p90",np.percentile(d,90,axis=0).round(1))
print("fit rms px median", np.median([x for _,x,_ in res]).round(2))
bl=np.array([[np.linalg.norm(project(p,np.array(xyz))-np.array(q)) for (_,xyz),q in zip(ref[4:],px[4:])] for *_,p in res])
print("back plate / tab corners vs hand clicks: median",np.median(bl,axis=0).round(1))
