// The device as a three.js model, for every page that shows it (docs/v4, docs/viewer).
// enclosure/generate.py writes the .json files beside this one from the board file; this
// module only assembles them. Hand-written: the generator does not touch it.
// Model space: mm, X east, Y north, Z toward the screen.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

// Every case is see-through: three transparent tints and clear. glow = the stage's light
// behind the device; edge = the glow along the case's edges (Fresnel: brightest where
// the surface turns away from the viewer), and its strength.
export const CASE = {
  ice: { color: 0x84baff, attenuationColor: 0x2f7dff, attenuationDistance: 5, roughness: 0.1, transmission: 0.95,
    glow: ["#1d47c8", "#0d1a62", "#060a24"], edge: 0x3d8dff, edgeGlow: 2.4 },
  orange: { color: 0xffd2a8, attenuationColor: 0xff6a00, attenuationDistance: 6, roughness: 0.2, transmission: 0.95,
    glow: ["#8a3a12", "#3a1a10", "#0f1016"], edge: 0xff8a3a, edgeGlow: 0.8 },
  purple: { color: 0xcdb2ff, attenuationColor: 0x6a2cff, attenuationDistance: 6, roughness: 0.2, transmission: 0.95,
    glow: ["#3a1a8a", "#1b1240", "#0f1016"], edge: 0x8a5cff, edgeGlow: 0.8 },
  clear: { color: 0xffffff, attenuationColor: 0xffffff, attenuationDistance: Infinity, roughness: 0.04, transmission: 0.98,
    glow: ["#2a2d44", "#15161f", "#0f1016"], edge: 0xc8d4ff, edgeGlow: 0.4 },
};
// Files ship as text: the host serves no .glb/.zip and blocks data: fetches.
async function fetchJson(path) {
  const url = new URL(`../${path}`, import.meta.url);   // paths are from docs/v4/
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
  return res.json();
}
export const b64Bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

const boxFromRect = ([x0, y0, x1, y1], z0, z1, material) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), material);
  m.position.set((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2);
  return m;
};

// The populated board, as KiCad exports it: uint16 positions over the board's box, one
// chunk per material. The mask is shared so the print scheme can recolour it.
function boardMesh(data, maskMat) {
  const bin = b64Bytes(data.bin).buffer;
  const g = new THREE.Group();
  g.position.fromArray(data.lo);
  g.scale.fromArray(data.scale);
  const mats = new Map();
  const material = (c) => {
    if (c.role === "mask") return maskMat;
    const key = c.role + c.color.join();
    if (!mats.has(key)) {
      mats.set(key, c.role === "pads"
        ? new THREE.MeshStandardMaterial({ color: 0xd8b25a, metalness: 1, roughness: 0.32, flatShading: true })
        : c.role === "body"
          ? new THREE.MeshStandardMaterial({ color: 0xbfae7e, roughness: 0.8, flatShading: true })
          : new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(...c.color, THREE.SRGBColorSpace), roughness: 0.55, flatShading: true }));
    }
    return mats.get(key);
  };
  for (const c of data.chunks) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Uint16Array(bin, c.vo, c.vc * 3), 3));
    geo.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, c.io, c.ic), 1));
    g.add(new THREE.Mesh(geo, material(c)));
  }
  return g;
}

// The flame across the back, drawn per scheme: every facet in ink, with a hairline of
// mask between facets so one ink still shows the faceting. Mirrored, so it reads right
// from behind.
function flameTexture(flame, scheme, slots, screws) {
  const [bx0, by0, bx1, by1] = flame.box;
  const c = document.createElement("canvas");
  c.width = 2048;
  c.height = Math.round((by1 - by0) / (bx1 - bx0) * c.width);
  const x = c.getContext("2d");
  const k = c.width / (bx1 - bx0);
  const unitsPerMm = (bx1 - bx0) / (flame.at[2] - flame.at[0]);
  x.translate(c.width, 0);
  x.scale(-k, k);
  x.translate(-bx0, -by0);
  const paths = flame.paths.map((d) => new Path2D(d));
  x.fillStyle = scheme.ink;
  for (const p of paths) x.fill(p);
  x.strokeStyle = scheme.mask;
  x.lineWidth = flame.gap * unitsPerMm;
  x.lineJoin = "round";
  for (const p of paths) x.stroke(p);
  // no print where the board is open: the display's ribbons, the screws
  x.setTransform(c.width / (flame.at[0] - flame.at[2]), 0, 0, c.height / (flame.at[3] - flame.at[1]), c.width, 0);
  for (const [x0, y0, x1, y1] of slots) x.clearRect(x0 - flame.at[0], y0 - flame.at[1], x1 - x0, y1 - y0);
  x.globalCompositeOperation = "destination-out";
  for (const [hx, hy] of screws.holes) {
    x.beginPath();
    x.arc(hx - flame.at[0], hy - flame.at[1], screws.d / 2 + 0.1, 0, 2 * Math.PI);
    x.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

// The stage behind the model: a soft glow in the case's colour, fading to the edge colour.
export function glowTexture([centre, mid, edge]) {
  const c = document.createElement("canvas");
  c.width = c.height = 512;
  const x = c.getContext("2d");
  const g = x.createRadialGradient(256, 230, 10, 256, 256, 360);
  g.addColorStop(0, centre);
  g.addColorStop(0.45, mid);
  g.addColorStop(1, edge);
  x.fillStyle = g;
  x.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export const enclosure = () => fetchJson("enclosure/enclosure.json");

// d: enclosure(); screenMap: the texture on the display.
export async function loadDevice(d, screenMap) {
  const z = d.z;
  const device = new THREE.Group();
  device.position.set(-d.board.w / 2, d.board.h / 2, -(z.top + z.floorOut) / 2);

  const caseMat = new THREE.MeshPhysicalMaterial({ thickness: 1.8, ior: 1.5, metalness: 0, envMapIntensity: 0.55 });
  const edge = { color: { value: new THREE.Color() }, strength: { value: 0 } };
  caseMat.onBeforeCompile = (shader) => {
    shader.uniforms.edgeColor = edge.color;
    shader.uniforms.edgeStrength = edge.strength;
    shader.fragmentShader = "uniform vec3 edgeColor;\nuniform float edgeStrength;\n" + shader.fragmentShader.replace(
      "#include <emissivemap_fragment>",
      "#include <emissivemap_fragment>\n" +
      "totalEmissiveRadiance += edgeColor * edgeStrength * pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 2.5);");
  };
  const maskMat = new THREE.MeshStandardMaterial({ roughness: 0.5, flatShading: true });
  const flameMat = new THREE.MeshStandardMaterial({ roughness: 0.6, alphaTest: 0.5, side: THREE.DoubleSide });

  const loader = new GLTFLoader();
  const loadPart = async (url) => {
    // GLB bytes ship base64 in JSON; one mesh per CAD face, merged back into one.
    const gltf = await loader.parseAsync(b64Bytes((await fetchJson(url)).glb).buffer, "");
    const toModel = new THREE.Matrix4().makeScale(1000, 1000, 1000).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
    const geos = [];
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((o) => {
      if (o.isMesh) geos.push(o.geometry.clone().applyMatrix4(o.matrixWorld).applyMatrix4(toModel));
    });
    const merged = mergeGeometries(geos);
    if (!merged) throw new Error(`${url}: faces could not be merged`);
    return new THREE.Group().add(new THREE.Mesh(merged, caseMat));
  };
  const [shell, bezel, tray, cover, joycap, boardData, packData] = await Promise.all([loadPart(d.parts.shell), loadPart(d.parts.bezel),
    loadPart(d.parts.tray), loadPart(d.parts.cover), loadPart(d.parts.joycap), fetchJson(d.board3d), fetchJson(d.pack3d)]);

  // Each part sits in its own group: the take-apart animation moves the groups, never the meshes.
  const board = new THREE.Group().add(boardMesh(boardData, maskMat));
  const [fx0, fy0, fx1, fy1] = d.flame.at;
  const flame = new THREE.Mesh(new THREE.PlaneGeometry(fx1 - fx0, fy1 - fy0), flameMat);
  flame.position.set((fx0 + fx1) / 2, -(fy0 + fy1) / 2, d.maskBack - 0.01);
  board.add(flame);
  // The camera module is fitted by hand, so the board file has no model of it.
  const [cx0, cy0, cx1, cy1] = d.camera;
  board.add(boxFromRect(d.camera, z.boardBack - 5.9, z.boardBack, new THREE.MeshStandardMaterial({ color: 0x1c1e24, roughness: 0.5 })));
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.6, 0.6, 40), new THREE.MeshStandardMaterial({ color: 0x0b0c14, roughness: 0.08, metalness: 0.3 }));
  lens.rotation.x = Math.PI / 2;
  lens.position.set((cx0 + cx1) / 2, -(cy0 + cy1) / 2, z.boardBack - 6.1);
  board.add(lens);
  const [vx0, vy0, vx1, vy1] = d.viewingArea;
  const panel = new THREE.Group();
  panel.add(boxFromRect(d.panel, z.panel[0], z.panel[1], new THREE.MeshStandardMaterial({ color: 0x0a0c0e, roughness: 0.25 })));
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(vx1 - vx0, vy1 - vy0), new THREE.MeshBasicMaterial({ map: screenMap, toneMapped: false }));
  screen.position.set((vx0 + vx1) / 2, -(vy0 + vy1) / 2, z.panel[1] + 0.02);
  panel.add(screen);
  // The M2 screws, from the back: head in the shell's counterbore, shank up into the bezel's chin.
  const sc = d.screws;
  const steel = new THREE.MeshStandardMaterial({ color: 0xc3c7cf, metalness: 1, roughness: 0.3 });
  const screws = new THREE.Group();
  for (const [hx, hy] of sc.holes) {
    const head = new THREE.Mesh(new THREE.CylinderGeometry(sc.head[0] / 2, sc.head[0] / 2, sc.head[1], 28), steel);
    head.rotation.x = Math.PI / 2;
    head.position.set(hx, -hy, sc.seat - sc.head[1] / 2);
    const shank = new THREE.Mesh(new THREE.CylinderGeometry(sc.d / 2, sc.d / 2 * 0.8, sc.length, 20), steel);
    shank.rotation.x = Math.PI / 2;
    shank.position.set(hx, -hy, sc.seat + sc.length / 2);
    screws.add(head, shank);
  }
  // The device's half of the pack's hold: the magnets in their pockets inside the back, so they move with it.
  const nickel = new THREE.MeshStandardMaterial({ color: 0xb9bbc2, metalness: 1, roughness: 0.35 });
  for (const m of d.pack.magnets.device) shell.add(boxFromRect([m.x - m.w / 2, m.y - m.l / 2, m.x + m.w / 2, m.y + m.l / 2], ...d.pack.magnets.deviceZ, nickel));
  // The battery pack: its board (the mask follows the print scheme), its magnetic connector, the
  // magnets that hold it, the clips and cells, then the tray round them and its cover. The male seats on
  // the receptacle on the device board's back (in the board's own model).
  const pack = new THREE.Group().add(boardMesh(packData, maskMat), tray, cover);
  // The joystick's printed cap rides on the stem, so it moves with the board; solid #5446e5.
  const capMat = new THREE.MeshPhysicalMaterial({ color: 0x5446e5, roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.3 });
  joycap.children[0].material = capMat;
  board.add(joycap);
  const parts = { shell, bezel, panel, board, screws, pack };
  for (const p of Object.values(parts)) device.add(p);

  const setPrint = (s) => {
    maskMat.color.set(s.mask);
    flameMat.map?.dispose();
    flameMat.map = s.ink ? flameTexture(d.flame, s, d.board.slots, d.screws) : null;
    flameMat.needsUpdate = true;
    flame.visible = !!s.ink;   // Incognito: a plain black board, no flame
  };
  const setTint = (name) => {
    const c = CASE[name];
    caseMat.color.set(c.color);
    caseMat.attenuationColor.set(c.attenuationColor);
    caseMat.attenuationDistance = c.attenuationDistance;
    caseMat.roughness = c.roughness;
    caseMat.transmission = c.transmission;
    edge.color.value.set(c.edge);
    edge.strength.value = c.edgeGlow;
  };
  return { device, parts, tray, cover, joycap, caseMat, setPrint, setTint };
}
