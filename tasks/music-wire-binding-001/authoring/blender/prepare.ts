// Bake a performance as an editable armature action, not an audio analyser.
// Run from the repository root before building the Blender file.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js'
import { importMotion } from '../src/music/motionFile'
import { wireModes, wires } from '../src/music/staples'
import { compile } from '../src/music/score'
import { motionWindow } from '../src/music/performer'
import { createPatch } from '../src/music/model'
import { Hand } from '../src/scene/hand'
import { deflection, orientation, poses } from '../src/scene/choreography'
import { makeWave } from '../src/audio/wav'

class BinaryReader {
  result?: ArrayBuffer
  onloadend!: () => void
  async readAsArrayBuffer(blob: Blob) {
    this.result = await blob.arrayBuffer()
    this.onloadend()
  }
}
Object.assign(globalThis, { FileReader: BinaryReader })
const folder = '.tmp/blender'
mkdirSync(folder, { recursive: true })
const scene = new T.Scene()
const asset = Uint8Array.from(readFileSync('public/hands/right.glb'))
const hands = await Promise.all(
  [-1, 1].map(async (sign) => new Hand((await new GLTFLoader().parseAsync(asset.buffer, '')).scene, sign)),
)
const fps = 30,
  lead = 0.6
const file = process.argv[2]
const score = importMotion(readFileSync(file, "utf8"))
if (score.setup && score.setup.focus !== 'staple') throw new Error('The Blender board requires a staple-only take')
const rack = score.setup?.rack.staple ?? createPatch('staple')
if (score.notes.some((n) => n.gesture?.some((v) => v.value !== rack.values[n.key]))) {
  throw new Error('Blender requires constant wire lengths throughout this take')
}
const take = compile(score, rack)
const frameCount = Math.ceil((lead + take.duration + 0.92) * fps)
const tracks: T.KeyframeTrack[] = []
const timelines = new Map<T.Object3D, { position: number[]; rotation: number[] }>()
const times: number[] = []
// Image frames and the exact extrema of the gesture share one timeline.
// Store the release separately from the preceding loaded shape, 0.5 ms apart.
const knots = new Set(Array.from({ length: frameCount }, (_, i) => i))
for (const stroke of take.strokes) {
  const release = stroke.impact?.time ?? stroke.hold
  const phases = stroke.trace
    ? [...stroke.trace.map((q) => q.time), release - 0.0005, release, release + 0.004, release + 0.015]
    : [-0.027, -0.012, -0.004, 0, stroke.impact?.time ?? 0.0005, 0.004, 0.015, 0.043]
  for (const rel of phases) {
    const frame = (stroke.at + rel + lead) * fps
    if (frame >= 0 && frame < frameCount - 1 && Math.abs(frame - Math.round(frame)) > 0.0001) knots.add(frame)
  }
}
const frames = [...knots].sort((a, b) => a - b)
const offsets: number[][] = []
const root = new T.Group()
root.name = 'Performers'
scene.add(root)
for (const [h, hand] of hands.entries()) {
  hand.group.name = h ? 'Right' : 'Left'
  root.add(hand.group)
  hand.group.traverse((obj) => {
    if (obj.name && obj !== hand.group) obj.name = (h ? 'R_' : 'L_') + obj.name
    if (obj === hand.group || obj instanceof T.Bone) timelines.set(obj, { position: [], rotation: [] })
  })
}

const arms: number[] = []
for (const i of frames) {
  const now = i / fps - lead
  times.push(i / fps)
  const window = motionWindow(take.strokes, now)
  const pair = poses(now, 'staple', window)
  for (let j = 0; j < 2; j++) {
    const h = hands[j],
      p = pair[j]
    h.pose(p.point, p.curl, orientation(j, p, 'staple'), p.tilt, p.fan, p.support)
    // Use the same loft rings as the live renderer, with fewer radial samples.
    const sleeve = h.arm.mesh.geometry.getAttribute('position')
    for (let k = 0; k < 54; k++)
      for (let a = 0; a < 36; a += 3) {
        const index = 36 * k + a
        arms.push(sleeve.getX(index) * 0.001, -sleeve.getZ(index) * 0.001, sleeve.getY(index) * 0.001)
      }
  }
  for (const [obj, frames] of timelines) {
    frames.position.push(...obj.position.toArray())
    frames.rotation.push(...obj.quaternion.toArray())
  }
  const values = rack.values.map(() => 0)
  for (const n of window) {
    const delta = now - n.at
    if (delta >= -0.045 && delta < n.hold + 0.55) values[n.slot] += deflection(n, delta)
  }
  offsets.push(values)
}
for (const [obj, series] of timelines) {
  if (obj.type !== 'Bone') tracks.push(new T.VectorKeyframeTrack(obj.uuid + '.position', times, series.position))
  tracks.push(new T.QuaternionKeyframeTrack(obj.uuid + '.quaternion', times, series.rotation))
}
root.scale.setScalar(0.001)
const clip = new T.AnimationClip('Wooden study', -1, tracks)
const glb = (await new GLTFExporter().parseAsync(scene, {
  binary: true,
  animations: [clip],
  onlyVisible: false,
  trs: true,
})) as ArrayBuffer
writeFileSync(folder + '/hands.glb', new Uint8Array(glb))
writeFileSync(folder + '/sleeves.bin', new Uint8Array(Float32Array.from(arms).buffer))
const geometry = wires.map((w, i) => ({ ...w, shank: rack.values[i] }))
const installed = geometry.map((wire, i) => wireModes(i, wire.shank))
writeFileSync(
  folder + '/events.json',
  JSON.stringify({
    fps,
    lead,
    frameCount,
    frames,
    offsets,
    geometry,
    installed,
    strokes: take.strokes,
  }),
)
const silence = lead
const wave = makeWave(
  { ...take, notes: take.notes.map((n) => ({ ...n, t: n.t + silence })), duration: take.duration + silence },
  1,
)
writeFileSync(folder + '/performance.wav', new Uint8Array(wave))
console.log(take.notes.length, 'contacts,', tracks.length, 'tracks,', frameCount, 'frames,', frames.length, 'poses')
