// node test.mjs: the page's frames against those recorded from Shell's app
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import * as car from './car.mjs'

const BITS = { CAR_FORWARD: 1, CAR_BACK: 2, CAR_LEFT: 4, CAR_RIGHT: 8, CAR_TURBO: 32, 0: 0 }
const lines = readFileSync(new URL('../recorded.h', import.meta.url), 'utf8').trim().split('\n')
assert.equal(lines.length, 15)
for (const line of lines) {
  const [, controls, bytes] = line.match(/^\{(.*), \{(.*)\}\},$/)
  const want = Uint8Array.from(bytes.split(',').map(Number))
  const c = controls.split(' | ').reduce((sum, name) => sum | BITS[name], 0)
  assert.deepEqual(await car.frame('QCAR', c), want, controls)
  assert.deepEqual(await car.decrypt(want), car.plainFrame('QCAR', c))
}
assert.deepEqual([...await car.frame('SL', car.BACK | car.LEFT | car.LIGHTS)], [1, 0, 1, 1, 0, 1, 0, 0])
assert.deepEqual([...await car.frame('SL', car.FORWARD | car.BACK | car.TURBO)], [1, 0, 0, 0, 0, 0, 1, 0])
assert.equal(await car.battery('QCAR', await car.encrypt(Uint8Array.of(0, 1, 2, 3, 64, ...Array(11).fill(0)))), 64)
assert.equal(await car.battery('SL', Uint8Array.of(87)), 87)
assert.equal(await car.battery('SL', Uint8Array.of(200)), null)
assert.deepEqual(['QCAR-12', 'SL-296 GTB', 'SLOW', undefined].map((n) => car.familyOf(n)), ['QCAR', 'SL', null, null])
console.log('web car: all tests passed')
