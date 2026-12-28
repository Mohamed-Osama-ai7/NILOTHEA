// Where water runs when it is poured over the head: node scripts/water.mjs MODEL.glb OUT.json
//
// From each start a drop follows the steepest way down the scanned surface. Where the stone turns under it, it
// falls straight down. This shows the shape's effect only: it is our calculation, not a record of ancient use.
import { writeFileSync } from "node:fs";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { MeshoptDecoder } from "meshoptimizer";
import * as T from "three";

const BASIN = -0.24; // below this a drop has reached one of the two basins
const STEP = 0.012;

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const document = await io.read(process.argv[2]);
const node = document.getRoot().listNodes().find((n) => n.getMesh());
const part = node.getMesh().listPrimitives()[0];
const from = part.getAttribute("POSITION");
const world = new T.Matrix4().fromArray(node.getWorldMatrix());
const points = new Float32Array(from.getCount() * 3);
const v = new T.Vector3();
for (let i = 0, e = []; i < from.getCount(); i++) v.fromArray(from.getElement(i, e)).applyMatrix4(world).toArray(points, i * 3);
const shape = new T.BufferGeometry();
shape.setAttribute("position", new T.BufferAttribute(points, 3));
shape.setIndex(new T.BufferAttribute(new Uint32Array(part.getIndices().getArray()), 1));
const ball = new T.Box3().setFromBufferAttribute(shape.attributes.position).getBoundingSphere(new T.Sphere());
shape.translate(...ball.center.negate()).scale(...Array(3).fill(1 / ball.radius));
shape.computeBoundingSphere();
const stone = new T.Mesh(shape, new T.MeshBasicMaterial({ side: T.DoubleSide }));
const ray = new T.Raycaster();
const down = new T.Vector3(0, -1, 0);

function touch(origin, direction, reach = 5) {
  ray.set(origin, direction);
  ray.far = reach;
  const hit = ray.intersectObject(stone)[0];
  if (!hit) return null;
  const normal = hit.face.normal.clone();
  if (normal.dot(direction) > 0) normal.negate();
  return { point: hit.point.clone(), normal };
}

function run(x, z) {
  let at = touch(new T.Vector3(x, 2, z), down);
  if (!at) return null;
  const line = [new T.Vector3(x, 1.05, z), at.point.clone().addScaledVector(at.normal, 0.004)];
  let normal = at.normal.clone();
  for (let i = 0; i < 400 && at.point.y > BASIN + 0.004; i++) {
    normal.lerp(at.normal, 0.35).normalize(); // small grooves of the inscriptions do not turn the stream
    const along = down.clone().addScaledVector(normal, -down.dot(normal));
    if (along.length() < 0.02) break; // it stands still on a flat place
    along.normalize();
    const ahead = at.point.clone().addScaledVector(along, STEP).addScaledVector(normal, 0.03);
    let next = touch(ahead, normal.clone().negate(), 0.07);
    if (!next || next.normal.y < -0.35) next = touch(at.point.clone().addScaledVector(along, 0.004).addScaledVector(normal, 0.012), down);
    if (!next || next.point.y > at.point.y + 0.004) break;
    at = next;
    line.push(at.point.clone().addScaledVector(at.normal, 0.004));
  }
  return line;
}

const lines = [];
for (let i = 0; i < 40; i++) {
  const angle = (i / 40) * Math.PI * 2;
  const line = run(Math.sin(angle) * 0.045, -0.29 + Math.cos(angle) * 0.045);
  if (line) lines.push(line);
}
const reached = lines.filter((l) => l.at(-1).y < BASIN + 0.03 && l.at(-1).y > BASIN - 0.1); // not over the edge
const kept = [];
for (const l of reached.toSorted((a, b) => b.at(-1).z - a.at(-1).z)) {
  const middle = (k) => k[Math.floor(k.length / 2)];
  if (kept.length < 14 && kept.every((k) => middle(k).distanceTo(middle(l)) > 0.03)) kept.push(l);
}
const smooth = kept.map((l) => new T.CatmullRomCurve3(l.filter((_, i) => i < 2 || i % 3 === 0 || i === l.length - 1)).getSpacedPoints(70));
writeFileSync(process.argv[3], JSON.stringify(smooth.map((l) => l.flatMap((p) => p.toArray().map((n) => Math.round(n * 1000) / 1000)))));
console.log(lines.length, "drops,", reached.length, "reached a basin,", kept.length, "kept");
for (const l of kept) console.log(l.length, l[1].toArray().map((n) => n.toFixed(2)).join(), "->", l.at(-1).toArray().map((n) => n.toFixed(2)).join());
