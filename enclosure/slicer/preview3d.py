#!/usr/bin/env python3
"""A 3D preview of a sliced .pwsz, built from the layer images in the file itself (not from the STL or the
slicer's project): one self-contained HTML page (three.js from a CDN) to orbit, with a height slider.

  preview3d.py FILE.pwsz [OUT.html] [--vox 0.3]

Each voxel holds the share of its pixels that are lit and the surface is drawn where that is 30 %, so flat
tilted faces come out flat; layer steps finer than a voxel are not drawn. For the checks every lit pixel
counts: anything not joined, voxel to voxel, to the first layer is drawn red, and so is anything that begins
with nothing under it.
"""
import argparse
import base64
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pwsz  # noqa: E402
from pwsz import Pwsz  # noqa: E402


def _job(args):
    path, layers, box, size = args
    f = Pwsz(path)
    x0, y0, x1, y1 = box
    out = np.zeros(size[::-1], np.float32)
    for i in layers:                                   # the share of each voxel that is lit, over its layers
        out += cv2.resize(f.layer(i)[y0:y1, x0:x1] * np.uint8(255), size, interpolation=cv2.INTER_AREA)
    out /= len(layers)
    return np.where(out > 0, np.maximum(out, 1), 0).astype(np.uint8)   # any lit pixel keeps the voxel above 0


def volume(path, vox):
    f = Pwsz(path)
    per = max(1, int(round(vox / pwsz.LH)))            # layers per voxel
    lit = np.zeros((pwsz.RES_Y, pwsz.RES_X), bool)
    for i in list(range(0, f.n, 25)) + [f.n - 1]:
        lit |= f.layer(i).astype(bool)
    ys, xs = np.nonzero(lit)
    pad = int(6 / pwsz.PX)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, pwsz.RES_X), min(ys.max() + pad, pwsz.RES_Y))
    size = (int((box[2] - box[0]) * pwsz.PX / vox), int((box[3] - box[1]) * pwsz.PY / vox))
    jobs = [(str(path), range(a, min(a + per, f.n)), box, size) for a in range(0, f.n, per)]
    with pwsz.pool(8) as pool:
        v = np.stack(pool.map(_job, jobs, chunksize=8))
    return v, box, per * pwsz.LH, f.n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--vox", type=float, default=0.3)
    ap.add_argument("--printer", type=Path, default=HERE / "printers/anycubic_photon_mono_m7_pro.json")
    ap.add_argument("--layer-height", type=float, default=0.1)
    a = ap.parse_args()
    from scipy import ndimage
    from skimage import measure
    pwsz.use_printer(a.printer, a.layer_height)
    out = a.out or a.file.with_suffix(".preview.html")
    cover, box, vz, n = volume(a.file, a.vox)
    v = cover > 0
    lab, count = ndimage.label(v, structure=np.ones((3, 3, 3)))
    grounded = np.zeros(count + 1, bool)
    grounded[np.unique(lab[0])] = True
    grounded[0] = False
    loose = (lab > 0) & ~grounded[lab]
    notes = []
    for k in range(1, count + 1):
        if not grounded[k]:
            z = np.nonzero((lab == k).any((1, 2)))[0]
            notes.append(f"piece not joined to the first layer: {float((lab == k).sum()) * a.vox * a.vox * vz:.2f} mm3, {z.min() * vz:.1f}-{z.max() * vz:.1f} mm up")
    starts = 0
    for k in range(1, v.shape[0]):                     # begins with nothing under it (one voxel of slack)
        below = cv2.dilate(v[k - 1].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        l2, n2 = ndimage.label(v[k], structure=np.ones((3, 3)))
        for c in sorted(set(range(1, n2 + 1)) - set(np.unique(l2[below]))):
            ys, xs = np.nonzero(l2 == c)
            loose[k:k + 4, max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3] |= v[k:k + 4, max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3]
            starts += 1
            notes.append(f"starts with nothing under it: {k * vz:.1f} mm up at x {(box[0] * pwsz.PX + xs.mean() * a.vox):.1f}, y {(box[1] * pwsz.PY + ys.mean() * a.vox):.1f} mm")
    # the surface sits where a voxel is 30 % lit: flat tilted faces come out flat, not as voxel steps
    verts, faces, _, _ = measure.marching_cubes(np.pad(cover, 1).astype(np.float32), 0.3 * 255)
    verts -= 1                                           # the padding
    idx = np.clip(np.round(verts).astype(int), 0, np.array(v.shape) - 1)
    red = ndimage.binary_dilation(loose, iterations=1)
    flag = red[idx[:, 0], idx[:, 1], idx[:, 2]].astype(np.uint8)
    # plate mm: x along the screen's long side, y its short side, z up from the plate
    mm = np.stack([box[0] * pwsz.PX + (verts[:, 2] + 0.5) * a.vox, box[1] * pwsz.PY + (verts[:, 1] + 0.5) * a.vox, (verts[:, 0] + 0.5) * vz], 1)
    mm[:, 2] = np.maximum(mm[:, 2], 0)
    plate = [pwsz.RES_X * pwsz.PX, pwsz.RES_Y * pwsz.PY]
    top = float(n * pwsz.LH)
    scale = 65535 / max(plate[0], plate[1], top)
    q = np.clip(np.round(mm * scale), 0, 65535).astype("<u2")
    meta = {"name": a.file.name, "layers": n, "layer_mm": pwsz.LH, "plate": plate, "top": top, "scale": scale, "vox": a.vox,
            "notes": notes, "tris": int(len(faces)), "first_mm2": float(v[0].sum() * a.vox * a.vox)}
    b64 = lambda b: base64.b64encode(b).decode()  # noqa: E731
    html = PAGE.replace("__META__", json.dumps(meta)).replace("__POS__", b64(q.tobytes())) \
               .replace("__IDX__", b64(faces.astype("<u4").tobytes())).replace("__FLAG__", b64(flag.tobytes()))
    out.write_text(html)
    print(f"{out}: {len(verts)} vertices, {len(faces)} triangles, {out.stat().st_size / 1e6:.1f} MB; voxel {a.vox} x {a.vox} x {vz:g} mm")
    print(f"pieces: {count}, joined to the first layer: {int(grounded.sum())}; beginnings with nothing under them: {starts}")
    for t in notes:
        print("  " + t)


PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><title>slice preview</title>
<style>
 html,body{margin:0;height:100%;background:#15171a;color:#dde;font:13px/1.4 -apple-system,Helvetica,sans-serif;overflow:hidden}
 #ui{position:fixed;left:12px;top:10px;right:12px;display:flex;gap:18px;align-items:center;flex-wrap:wrap;pointer-events:none}
 #ui *{pointer-events:auto} #name{font-weight:600} input[type=range]{width:340px}
 #notes{position:fixed;left:12px;bottom:10px;max-width:60%;max-height:30%;overflow:auto;color:#f88;white-space:pre-line}
 button{background:#2a2e35;color:#dde;border:1px solid #444;border-radius:4px;padding:3px 9px}
</style>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<div id="ui"><span id="name"></span>
 <label>show up to <input id="cut" type="range" min="0" max="1000" value="1000"> <span id="cutv"></span></label>
 <button id="hang">as it hangs on the printer</button><button id="reset">reset view</button>
 <span id="info"></span></div>
<div id="notes"></div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const M = __META__;
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const pos16 = new Uint16Array(bytes("__POS__").buffer), idx = new Uint32Array(bytes("__IDX__").buffer), flag = bytes("__FLAG__");
const nV = pos16.length / 3, pos = new Float32Array(nV * 3), col = new Float32Array(nV * 3);
for (let i = 0; i < nV; i++) {            // three.js: y is up. plate x -> x, plate y -> -z, height -> y
  pos[3*i] = pos16[3*i] / M.scale - M.plate[0] / 2; pos[3*i+2] = M.plate[1] / 2 - pos16[3*i+1] / M.scale; pos[3*i+1] = pos16[3*i+2] / M.scale;
  if (flag[i]) { col[3*i] = 1; col[3*i+1] = .12; col[3*i+2] = .1 } else { col[3*i] = .93; col[3*i+1] = .80; col[3*i+2] = .25 }
}
const g = new THREE.BufferGeometry();
g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
const renderer = new THREE.WebGLRenderer({antialias: true}); renderer.setPixelRatio(devicePixelRatio); renderer.localClippingEnabled = true;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x15171a);
const cam = new THREE.PerspectiveCamera(35, 1, 1, 3000);
const ctl = new OrbitControls(cam, renderer.domElement);
const clip = new THREE.Plane(new THREE.Vector3(0, -1, 0), M.top + 1);
const mat = new THREE.MeshStandardMaterial({vertexColors: true, roughness: .55, metalness: 0, side: THREE.DoubleSide, clippingPlanes: [clip]});
const world = new THREE.Group(); scene.add(world);
world.add(new THREE.Mesh(g, mat));
const plate = new THREE.Mesh(new THREE.BoxGeometry(M.plate[0], 3, M.plate[1]), new THREE.MeshStandardMaterial({color: 0x8a9099, roughness: .8}));
plate.position.y = -1.5; world.add(plate);
const grid = new THREE.GridHelper(Math.max(...M.plate), Math.round(Math.max(...M.plate) / 10), 0x555c66, 0x3a4048); grid.position.y = .02; world.add(grid);
scene.add(new THREE.HemisphereLight(0xffffff, 0x334455, 1.1));
const d1 = new THREE.DirectionalLight(0xffffff, 1.6); d1.position.set(120, 200, 160); scene.add(d1);
const d2 = new THREE.DirectionalLight(0xffffff, .7); d2.position.set(-160, 60, -120); scene.add(d2);
function reset() { ctl.target.set(0, M.top / 2 * (world.scale.y), 0); cam.position.set(150, M.top * .7 * world.scale.y + 40 * world.scale.y, 230); ctl.update() }
function size() { renderer.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix() }
addEventListener('resize', size); size(); reset();
const cut = document.getElementById('cut'), cutv = document.getElementById('cutv');
function setCut() { const h = cut.value / 1000 * M.top; clip.normal.set(0, world.scale.y < 0 ? 1 : -1, 0); clip.constant = h + .01;
  cutv.textContent = h.toFixed(1) + ' mm (layer ' + Math.min(M.layers, Math.round(h / M.layer_mm)) + ' of ' + M.layers + ')' }
cut.oninput = setCut; setCut();
document.getElementById('hang').onclick = () => { world.scale.y *= -1; setCut(); reset() };
document.getElementById('reset').onclick = reset;
document.getElementById('name').textContent = M.name;
document.getElementById('info').textContent = 'built from the file\'s ' + M.layers + ' layers, ' + M.vox + ' mm voxels; first layer ' + M.first_mm2.toFixed(0) + ' mm2 on the plate; red = not joined to the first layer or starting in mid-air';
document.getElementById('notes').textContent = M.notes.length ? M.notes.join('\n') : '';
(function loop() { requestAnimationFrame(loop); renderer.render(scene, cam) })();
</script></body></html>
"""

if __name__ == "__main__":
    main()
