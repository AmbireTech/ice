"""Plate AF: two fronts and nothing else. L = plate AE's front (roll 45, lean 100: lower-left corner down), its stood points.
R = the same mesh with roll -45 (lower-right corner down), corner_points.py's points. Compensation as AE."""
import json, os, subprocess, sys, shutil
from pathlib import Path
import numpy as np, trimesh
R=Path.cwd(); F=R/'work/slicer-eval/final2'; O=F/'AF'; sys.path[:0]=[str(R.parent/'slicer')]
import pwsz
pwsz.use_printer(R.parent/'slicer/printers/anycubic_photon_mono_m7_pro.json',0.1)
for tag,src,pts,shift,sx in (('any','AE/in','AE/base/bezel.points.json',(0,0),0.),('sat','AE/in_s','AE/base/bezel_s.points.json',(-1.36,-4.4),-9.5)):
    sp=F/src/'profile'; p=json.loads((sp/'profile.json').read_text()); bz=p['parts']['bezel']; sh=p['parts']['shell']
    ref=trimesh.load(sp/bz['reference_stl']); pose=json.loads(json.dumps(bz['pose']))
    a,l=np.radians(-45),np.radians(100)
    rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); rx=np.array([[1,0,0],[0,np.cos(l),-np.sin(l)],[0,np.sin(l),np.cos(l)]])
    pose['R']=(rx@rz).tolist(); pose['t']=[0.,0.,0.]
    b=pwsz.placed(ref,pose).bounds; bb=np.array(bz['placed_bounds']); sb=np.array(sh['placed_bounds'])
    pose['t']=[float((sb[0][0]+sb[1][0])/2-(b[0][0]+b[1][0])/2),float((bb[0][1]+bb[1][1])/2-(b[0][1]+b[1][1])/2),float(5-b[0][2])]
    mL,mR=pwsz.placed(ref,bz['pose']),pwsz.placed(ref,pose); assert mR.is_watertight and mR.volume>0
    # corner_points.py input: R alone, under the name it has rules for
    d=O/tag/'inR'; (d/'profile').mkdir(parents=True,exist_ok=True); mR.export(d/'bezel_placed.stl'); shutil.copy(sp/bz['reference_stl'],d/'profile/reference_bezel.stl')
    q=json.loads(json.dumps(bz)); q['pose']=pose; (d/'profile/profile.json').write_text(json.dumps({**p,'parts':{'bezel':q}}))
    print(tag,subprocess.run([sys.executable,'encrust/scripts/corner_points.py',str(d),str(d/'points.json')],capture_output=True,text=True,check=True).stdout.strip())
    pR=json.loads((d/'points.json').read_text())['bezel']; pL=json.loads((F/pts).read_text())['points']
    # the plate: both fronts, moved for the printer
    t=O/tag/'in'; t.mkdir(exist_ok=True); s=np.array([*shift,0.])
    for nm,m,e in (('frontL',mL,0.),('frontR',mR,sx)):
        m=m.copy(); m.apply_translation(s+[e,0,0]); m.export(t/f'{nm}_placed.stl'); print(tag,nm,m.bounds.round(2).tolist())
    (t/'points.json').write_text(json.dumps({'frontL':(np.array(pL)+s).tolist(),'frontR':(np.array(pR)+s+[sx,0,0]).tolist()}))
    if tag=='any':     # the profile the container writer and the check read: L as "bezel", R as "shell"
        pr=t/'profile'; (pr/'reference_check').mkdir(parents=True,exist_ok=True); ref.export(pr/'reference_front.stl')
        lo,hi=mR.bounds; w=json.loads(json.dumps(q)); w.update(placed_bounds=mR.bounds.tolist(),window=sh['window'],reference_stl='reference_front.stl')
        l2=json.loads(json.dumps(bz)); l2['reference_stl']='reference_front.stl'
        x0,y0,x1,y1=w['window']; assert x0*pwsz.PX<lo[0] and x1*pwsz.PX>hi[0] and y0*pwsz.PY<lo[1] and y1*pwsz.PY>hi[1],(w['window'],lo,hi)
        (pr/'profile.json').write_text(json.dumps({**p,'parts':{'bezel':l2,'shell':w},'cosmetic_faces':{'bezel':[0,0,1],'shell':[0,0,1]}}))
        np.save(pr/'region_all.npy',np.zeros((1264,2236),np.uint8)); (pr/'template').exists() or os.symlink((sp/'template').resolve(),pr/'template')
