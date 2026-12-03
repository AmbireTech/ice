#!/usr/bin/env python3
"""The .pwsz container (as CHITUBOX writes it for Anycubic printers) and the rasteriser.

Layers are `layer_images/layer_N.pw0Img`: 16-bit big-endian words, colour (0 or 15) in the top
4 bits, run length in the low 12, row by row over the whole screen. No anti-aliasing.
Other code reads this module's RES_X, RES_Y, PX, PY, LH as `pwsz.NAME` after use_printer().
"""
import io
import re
import json
import struct
import zipfile
from pathlib import Path

import cv2
import numpy as np

# The printer in use: set once by use_printer() from a printers/*.json file.
RES_X = RES_Y = 0
PX = PY = 0.0
PRINTER_FILE = None
LH = 0.1                                     # layer height, mm: set from the profile
SCENE_HEAD = "<4IfI6fI"
SCENE_REC0 = 16 + 64 + struct.calcsize(SCENE_HEAD) + 256 + 8
VOL_REC = "<Iff8If"


def use_printer(path, layer_height=None):
    """Load a printer definition (printers/*.json) into this module."""
    global RES_X, RES_Y, PX, PY, LH, PRINTER_FILE
    PRINTER_FILE = str(path)
    d = json.loads(Path(path).read_text())
    if d.get("format") != "pwsz-pw0":
        raise SystemExit(f"{path}: format {d.get('format')!r} is not supported (only pwsz-pw0)")
    RES_X, RES_Y = d["resolution"]
    PX, PY = d["pixel_mm"]
    if layer_height:
        LH = layer_height
    return d


def pool(procs, init=None, initargs=()):
    """A pool of fresh processes that know the printer. Fresh (spawned), not forked: a fork taken
    after the maths libraries have started their threads can hang."""
    import multiprocessing as mp
    return mp.get_context("spawn").Pool(procs, initializer=_pool_init, initargs=(PRINTER_FILE, LH, init, initargs))


def _pool_init(printer, lh, init, initargs):
    use_printer(printer, lh)
    if init:
        init(*initargs)


def load_vox(npz):
    """A profile's support bit volume (stored one layer per key): (layers, rows, columns / 8)."""
    return np.stack([npz[f"L{k}"] for k in range(int(npz["layers"]))])


def log(*a):
    print(*a, flush=True)


def unrle(data):
    w = np.frombuffer(data, dtype=">u2")
    img = np.repeat((w >> 12).astype(np.uint8), (w & 0xFFF).astype(np.int64))
    if img.size != RES_X * RES_Y:
        raise SystemExit(f"a layer decodes to {img.size} pixels, not {RES_X * RES_Y}")
    return (img.reshape(RES_Y, RES_X) > 0).astype(np.uint8)


def rle(frame):
    flat = frame.reshape(-1)
    edges = np.flatnonzero(flat[1:] != flat[:-1]) + 1
    starts = np.concatenate([[0], edges])
    runs = np.diff(np.concatenate([starts, [flat.size]]))
    cols = (flat[starts] > 0).astype(np.uint16) * 15
    full, rest = np.divmod(runs, 4095)
    count = full + (rest > 0)
    idx = np.repeat(np.arange(len(runs)), count)
    words = np.full(len(idx), 4095, np.uint16)
    last = np.cumsum(count) - 1
    words[last[rest > 0]] = rest[rest > 0]
    words |= (cols[idx] << 12)
    return words.astype(">u2").tobytes()


def layer_names(z):
    return sorted((n for n in z.namelist() if n.startswith("layer_images/")),
                  key=lambda n: int(n.split("_")[-1].split(".")[0]))


class Pwsz:
    """A .pwsz opened for reading."""

    def __init__(self, path):
        self.path = path
        self.z = zipfile.ZipFile(path)
        self.names = layer_names(self.z)
        self.n = len(self.names)
        self.scene = self.z.read("scene.slice")
        self.controller = json.loads(self.z.read("layers_controller.conf"))
        self.profile = json.loads(self.z.read("anycubic_photon_resins.pwsp"))
        self.info = json.loads(self.z.read("print_info.json"))

    def layer(self, k):
        return unrle(self.z.read(self.names[k]))

    def areas(self):
        return [struct.unpack_from("<f", self.scene, SCENE_REC0 + i * 64 + 4)[0] for i in range(self.n)]

    def table(self):
        """The per-layer exposure/lift table, as comparable tuples."""
        return [(round(p["exposure_time"], 4), round(p["layer_thickness"], 4), round(p["zup_height"], 4),
                 round(p["zup_speed"], 4)) for p in self.controller["paras"]]


def controller_for(n, rule):
    """layers_controller.conf for n layers from the reference's rule (see resin_profile.settings_rule)."""
    paras = []
    for i in range(n):
        if i < len(rule["head"]):
            e, zh, zs = rule["head"][i]
        else:
            e, zh, zs = rule["normal"]
        z0 = np.float32(i) * np.float32(LH)
        # key order as CHITUBOX writes it: the printer's reader is not known to be order-blind
        paras.append({"layer_index": i, "exposure_time": e, "layer_minheight": float(z0),
                      "layer_thickness": float(np.float32(i + 1) * np.float32(LH) - z0), "zup_height": zh, "zup_speed": zs})
    return {"count": n, "paras": paras}


def scene_slice(areas, software):
    n = len(areas)
    out = bytearray(b"ANYCUBIC-PWSZ".ljust(16, b"\0") + software.encode()[:63].ljust(64, b"\0"))
    out += struct.pack(SCENE_HEAD, 3, 1, 0, 0, 1.0, n, 0, 0, 0, 0, 0, 0, 0)
    out += bytes(256) + b"<---" + struct.pack("<I", n)
    for i, a in enumerate(areas):
        out += struct.pack("<6fIf8I", float(np.float32(i + 1) * np.float32(LH)), a, 0, 0, 0, 0, 1, a, *([0] * 8))
    return bytes(out + b"--->")


def layer_volumes(areas):
    data = struct.pack("<IfII", 0x20251024, 0.2, 1, len(areas))
    for i, a in enumerate(areas):
        data += struct.pack(VOL_REC, i + 1, float(np.float32(i + 1) * np.float32(LH)), LH, *([0] * 8), a)
    return data


def zip_put(o, name, data):
    """One entry with the header fields CHITUBOX writes (DOS origin, 1980 date, no attributes)."""
    zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    zi.date_time = (1980, 1, 0, 0, 0, 0)       # day 0, as CHITUBOX has it (ZipInfo's constructor refuses it)
    zi.compress_type, zi.create_system, zi.create_version, zi.external_attr = zipfile.ZIP_DEFLATED, 0, 0, 0
    zi.internal_attr = int(name.endswith((".conf", ".json", ".pwsp")))
    with o.open(zi, "w") as f:               # not writestr: it would stamp Unix permissions on the entry
        f.write(data.encode() if isinstance(data, str) else data)


def resins_at(pwsp):
    """The reference's resin file with its user resin's layer thickness set to LH (CHITUBOX writes the sliced
    thickness there: a 0.05 mm file of the owner's has 0.05000000074505806). Nothing else in it changes."""
    text = pwsp.decode()
    head, user = text[:text.index('"user_resins"')], text[text.index('"user_resins"'):]
    new, n = re.subn(r'("zthick": )[0-9.eE+-]+', lambda m: m.group(1) + repr(float(np.float32(LH))), user)
    if n != 1:
        raise SystemExit(f"resin file: {n} layer thicknesses under user_resins, expected 1")
    return (head + new).encode()


def write_pwsz(path, template, blobs, areas, controller, previews=None):
    """template: {name: bytes} of the reference's non-layer entries (kept verbatim unless rebuilt here)."""
    info = json.loads(template["print_info.json"])
    ml = sum(areas) * LH / 1000
    lift = sum(2 * p["zup_height"] / p["zup_speed"] for p in controller["paras"])
    info["cost"] = info["cost"] * ml / info["volume"]
    info["volume"] = ml
    info["print_time"] = int(round(sum(p["exposure_time"] for p in controller["paras"]) + lift))
    software = template["scene.slice"][16:80].split(b"\0")[0].decode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as o:
        for k in (0, 1):
            name = f"preview_images/preview_{k}.png"
            zip_put(o, name, previews[k] if previews else template[name])
        zip_put(o, "software_info.conf", template["software_info.conf"])
        zip_put(o, "layers_controller.conf", json.dumps(controller, indent=4))
        zip_put(o, "print_info.json", json.dumps(info, indent=4))
        zip_put(o, "anycubic_photon_resins.pwsp", resins_at(template["anycubic_photon_resins.pwsp"]))
        zip_put(o, "scene.slice", scene_slice(areas, software))
        zip_put(o, "calc_layer_volumes.data", layer_volumes(areas))
        for i, b in enumerate(blobs):
            zip_put(o, f"layer_images/layer_{i}.pw0Img", b)
        for zi in o.filelist:                  # zipfile stamps Unix permissions on write; CHITUBOX has none
            zi.external_attr = 0
    tmp = path.with_name(path.name + ".part")
    tmp.write_bytes(buf.getvalue())
    tmp.replace(path)
    return info


# ───────────────────────────────────────────────────────────── meshes on the plate

def placed(mesh, pose):
    """p_plate = S * (R @ (m - c0)) + t."""
    m = mesh.copy()
    a = np.diag(pose["S"]) @ np.array(pose["R"])
    m.vertices = (m.vertices - np.array(pose["c0"])) @ a.T + np.array(pose["t"])
    if np.linalg.det(a) < 0:
        m.invert()
    return m


def to_plate(pose, pts):
    a = np.diag(pose["S"]) @ np.array(pose["R"])
    return (np.asarray(pts, float) - np.array(pose["c0"])) @ a.T + np.array(pose["t"])


def to_model(pose, pts):
    a = np.diag(pose["S"]) @ np.array(pose["R"])
    return (np.asarray(pts, float) - np.array(pose["t"])) @ np.linalg.inv(a).T + np.array(pose["c0"])


def cuts(mesh, nz):
    """The mesh's cross-sections at every layer's middle: nz lists of shapely polygons."""
    heights = (np.arange(nz) + 0.5) * LH
    out = []
    for sec in mesh.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=list(heights)):
        if sec is None:
            out.append([])
            continue
        t = sec.metadata["to_3D"]
        if not np.allclose(t[:3, :3], np.eye(3), atol=1e-9) or not np.allclose(t[:2, 3], 0, atol=1e-9):
            raise SystemExit("section_multiplane: the sections are not in the mesh's own x, y")
        out.append(sorted(sec.polygons_full, key=lambda p: -p.area))
    return out


def window(lo, hi, pad=8):
    return (max(int(lo[0] / PX) - pad, 0), max(int(lo[1] / PY) - pad, 0),
            min(int(hi[0] / PX) + pad, RES_X), min(int(hi[1] / PY) + pad, RES_Y))


def _px(c, x0, y0):
    return np.round((np.asarray(c)[:, :2] / (PX, PY) - (x0, y0)) * 16 - 8).astype(np.int32)


def raster(polys, win):
    """Polygons (mm) to pixels in a window: a pixel is on when its centre is inside (even-odd over
    all rings), by exact scanline crossings. No pixel is added for merely touching the outline."""
    x0, y0, x1, y1 = win
    h, w = y1 - y0, x1 - x0
    rings = []
    for p in polys:
        rings.append(np.asarray(p.exterior.coords)[:, :2])
        rings += [np.asarray(r.coords)[:, :2] for r in p.interiors]
    if not rings:
        return np.zeros((h, w), np.uint8)
    a = np.concatenate([r[:-1] for r in rings]) / (PX, PY) - (x0 + 0.5, y0 + 0.5)     # pixel centres at integers
    b = np.concatenate([r[1:] for r in rings]) / (PX, PY) - (x0 + 0.5, y0 + 0.5)
    lo = np.where((a[:, 1] <= b[:, 1])[:, None], a, b)
    hi = np.where((a[:, 1] <= b[:, 1])[:, None], b, a)
    r0 = np.ceil(lo[:, 1]).astype(np.int64)            # rows y with lo.y <= y < hi.y
    r1 = np.ceil(hi[:, 1]).astype(np.int64)
    r0c, r1c = np.clip(r0, 0, h), np.clip(r1, 0, h)
    cnt = r1c - r0c
    keep = cnt > 0
    if not keep.any():
        return np.zeros((h, w), np.uint8)
    lo, hi, r0c, cnt = lo[keep], hi[keep], r0c[keep], cnt[keep]
    e = np.repeat(np.arange(len(cnt)), cnt)
    rows = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt) + r0c[e]
    x = lo[e, 0] + (rows - lo[e, 1]) * (hi[e, 0] - lo[e, 0]) / (hi[e, 1] - lo[e, 1])
    cols = np.clip(np.ceil(x).astype(np.int64), 0, w)   # the first pixel centre at or right of the crossing
    diff = np.zeros((h, w + 1), np.int32)
    np.add.at(diff, (rows, cols), 1)
    return (np.cumsum(diff[:, :w], axis=1) & 1).astype(np.uint8)


def fill_ring(img, ring_mm, win, val=1):
    cv2.fillPoly(img, [_px(ring_mm, win[0], win[1])], val, cv2.LINE_8, 4)


# ───────────────────────────────────────────────────────────── support primitives

SEG = ("x0", "y0", "z0", "d0", "x1", "y1", "z1", "d1")     # a round segment, z0 < z1, diameters across the axis
_CIRC = np.stack([np.cos(np.linspace(0, 2 * np.pi, 28, endpoint=False)), np.sin(np.linspace(0, 2 * np.pi, 28, endpoint=False))], 1)


def segment_rings(segs, z):
    """The segments' cross-sections at height z: a list of polygons (mm). A round bar cut by a level
    plane is an ellipse, its long axis along the bar's lean."""
    if len(segs) == 0:
        return []
    s = segs[(segs[:, 2] <= z) & (segs[:, 6] > z)]
    if len(s) == 0:
        return []
    t = ((z - s[:, 2]) / (s[:, 6] - s[:, 2]))[:, None]
    c = s[:, 0:2] + t * (s[:, 4:6] - s[:, 0:2])
    d = s[:, 3] + t[:, 0] * (s[:, 7] - s[:, 3])
    axis = s[:, 4:7] - s[:, 0:3]
    length = np.linalg.norm(axis, axis=1)
    h = np.linalg.norm(axis[:, :2], axis=1)
    uz = np.maximum(axis[:, 2] / length, 0.05)
    major = np.minimum(d / uz, d + h)
    ang = np.arctan2(axis[:, 1], axis[:, 0])
    rings = []
    for ci, di, mi, ai in zip(c, d, major, ang):
        e = _CIRC * (mi / 2, di / 2)
        ca, sa = np.cos(ai), np.sin(ai)
        rings.append(np.stack([e[:, 0] * ca - e[:, 1] * sa, e[:, 0] * sa + e[:, 1] * ca], 1) + ci)
    return rings


def pad_rings(pads, z, base):
    """The base pads at height z: squares that grow with height
    (base: {"top": mm, "side0": side at the plate's first layer, "grow": mm of side per mm of height})."""
    if z >= base["top"] or len(pads) == 0:
        return []
    side = base["side0"] + base["grow"] * (z - LH / 2)
    q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * side / 2
    return [q + p for p in np.asarray(pads)[:, :2]]
