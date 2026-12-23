// What the cars understand: the same frames as the radio's car_proto.h, for
// the test page (index.html). test.mjs checks them against recorded ones.
// To drive a car from Chrome: python3 -m http.server 8766 --bind 127.0.0.1 -d <this folder>

export const FORWARD = 1, BACK = 2, LEFT = 4, RIGHT = 8, LIGHTS = 16, TURBO = 32

const full = (last) => `d44bc439-abfd-45a2-b575-9254161296${last}`
export const FAMILIES = {
  QCAR: { control: full('00'), battery: full('01'), repeatMs: 20 },
  SL: { control: '0000fff1-0000-1000-8000-00805f9b34fb', battery: '00002a19-0000-1000-8000-00805f9b34fb', repeatMs: 100 },
}

export const familyOf = (name = '') => name.startsWith('QCAR-') ? 'QCAR' : name.startsWith('SL-') ? 'SL' : null

const KEY = Uint8Array.of(0x34, 0x52, 0x2a, 0x5b, 0x7a, 0x6e, 0x49, 0x2c, 0x08, 0x09, 0x0a, 0x9d, 0x8d, 0x2a, 0x23, 0xf8)
const CBC = { name: 'AES-CBC', iv: new Uint8Array(16) }
const key = crypto.subtle.importKey('raw', KEY, 'AES-CBC', false, ['encrypt', 'decrypt'])

// One AES block. The browser has no ECB: the first block of CBC under a zero
// IV is the same thing.
export async function encrypt(block) {
  return new Uint8Array(await crypto.subtle.encrypt(CBC, await key, block)).slice(0, 16)
}

export async function decrypt(block) {
  // CBC insists on a padding block: make the one that belongs to this block
  const padding = await encrypt(block.map((b) => b ^ 16))
  return new Uint8Array(await crypto.subtle.decrypt(CBC, await key, Uint8Array.of(...block, ...padding)))
}

export function plainFrame(family, c) {
  const one = (bit, not) => (c & bit && !(c & not) ? 1 : 0)
  const moves = [one(FORWARD, BACK), one(BACK, FORWARD), one(LEFT, RIGHT), one(RIGHT, LEFT)]
  if (family === 'SL') return Uint8Array.of(1, ...moves, c & LIGHTS ? 1 : 0, c & TURBO ? 1 : 0, 0)
  // lights: 0 is on
  return Uint8Array.of(0, 0x43, 0x54, 0x4c, ...moves, c & LIGHTS ? 0 : 1, c & TURBO ? 0x64 : 0x50, 0, 0, 0, 0, 0, 0)
}

export async function frame(family, c) {
  const plain = plainFrame(family, c)
  return family === 'QCAR' ? encrypt(plain) : plain
}

export async function battery(family, data) {
  if (data.length !== (family === 'QCAR' ? 16 : 1)) return null
  const charge = family === 'QCAR' ? (await decrypt(data))[4] : data[0]
  return charge <= 100 ? charge : null
}
