"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef, useState, type RefObject } from "react";
import {
  CatmullRomCurve3, Color, Float32BufferAttribute, MathUtils, ShaderMaterial, Spherical, TubeGeometry, Vector3,
  type DirectionalLight, type Mesh, type Object3D, type PerspectiveCamera,
} from "three";
import { loadModel, release } from "@/lib/load";
import { dress, fit } from "@/lib/look";
import { STOPS } from "@/lib/stops";
import WATER from "@/model/ent_model_w302.water.json";

/** What the page tells the scene. Kept outside React: it changes with every scroll. */
export type Course = {
  at: number; // 0 is the first stop, 1 the second; 0.5 is half way
  spin: number; // how far the visitor turned the statue
  lamp: number; // how far the visitor moved the light, in degrees
  still: boolean; // the visitor asked their device for less movement
};

const views = STOPS.map(({ from, to, light }) => {
  const target = new Vector3(...to);
  return {
    target, eye: new Spherical().setFromVector3(new Vector3(...from).sub(target)),
    lamp: new Spherical().setFromVector3(new Vector3(...light)),
  };
});
const mixAngle = (a: number, b: number, t: number) => a + MathUtils.euclideanModulo(b - a + Math.PI, Math.PI * 2) * t - Math.PI * t;
const ease = (t: number) => t * t * (3 - 2 * t);

function Statue({ data, onReady, onError }: { data: ArrayBuffer; onReady: () => void; onError: () => void }) {
  const [object, setObject] = useState<Object3D | null>(null);
  const invalidate = useThree((s) => s.invalidate);
  const events = useRef({ onReady, onError });
  useEffect(() => { events.current = { onReady, onError }; });
  useEffect(() => {
    let mine: Object3D | null = null;
    let gone = false;
    loadModel(data).then(
      (loaded) => {
        if (gone) return release(loaded);
        mine = loaded;
        setObject(fit(dress(loaded)));
        invalidate();
        requestAnimationFrame(() => requestAnimationFrame(() => events.current.onReady()));
      },
      () => { if (!gone) events.current.onError(); },
    );
    return () => { gone = true; if (mine) release(mine); };
  }, [data, invalidate]);
  return object ? <primitive object={object} /> : null;
}

const WATER_COLOURS = { deep: { value: new Color("#0d7f93") }, bright: { value: new Color("#e6feff") } };
const NOISE = `float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  #define H(q) fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453)
  return mix(mix(H(i), H(i + vec2(1.0, 0.0)), f.x), mix(H(i + vec2(0.0, 1.0)), H(i + vec2(1.0, 1.0)), f.x), f.y); }`;

/** The streams follow lines computed on the scan (scripts/water.mjs). Only the part already poured is drawn. */
function streams() {
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { poured: { value: 0 }, clock: { value: 0 }, fade: { value: 1 }, ...WATER_COLOURS },
    vertexShader: `attribute float seed; uniform float clock; varying float along, lane, rim; varying vec2 turn; ${NOISE}
      void main() { along = uv.x; lane = seed; turn = uv;
        float swell = noise(vec2(uv.x * 26.0 - clock * 3.2, seed)) * 1.5 + 0.35;
        vec4 p = modelViewMatrix * vec4(position + normal * (swell - 1.0) * 0.005, 1.0);
        rim = 1.0 - abs(dot(normalize(normalMatrix * normal), normalize(-p.xyz))); gl_Position = projectionMatrix * p; }`,
    fragmentShader: `uniform float poured, clock, fade; uniform vec3 deep, bright; varying float along, lane, rim; varying vec2 turn; ${NOISE}
      void main() { if (along > poured) discard;
        float run = noise(vec2(along * 46.0 - clock * 5.5, lane * 7.0 + turn.y * 4.0));
        float shine = smoothstep(0.62, 0.95, run) * 0.75 + pow(rim, 3.0) * 0.55;
        float tip = smoothstep(poured, poured - 0.03, along);
        gl_FragColor = vec4(mix(deep, bright, clamp(shine, 0.0, 1.0)), fade * tip * (0.4 + 0.55 * clamp(shine + rim * 0.4, 0.0, 1.0)));
        #include <colorspace_fragment> }`,
  });
  const lines = WATER.map((numbers, i) => {
    const points = Array.from({ length: numbers.length / 3 }, (_, k) => new Vector3(...(numbers.slice(k * 3, k * 3 + 3) as [number, number, number])));
    const line = new TubeGeometry(new CatmullRomCurve3(points), 220, 0.0062, 8);
    line.setAttribute("seed", new Float32BufferAttribute(new Array(line.attributes.position!.count).fill(i * 3.7), 1));
    return line;
  });
  return { material, lines };
}

function pool() {
  return new ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { clock: { value: 0 }, fade: { value: 0 }, ...WATER_COLOURS },
    vertexShader: `varying vec3 place, eye; void main() { vec4 w = modelMatrix * vec4(position, 1.0); place = w.xyz; eye = cameraPosition - w.xyz;
      gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform float clock, fade; uniform vec3 deep, bright; varying vec3 place, eye; ${NOISE}
      void main() { vec2 p = place.xz * 30.0;
        vec2 bend = vec2(noise(p * 0.6 + clock * 0.25), noise(p * 0.6 + 40.0 - clock * 0.2)) * 2.4;
        float a = noise(p * vec2(0.55, 1.25) + bend + clock * 0.35), b = noise(p * vec2(0.8, 1.7) - bend - clock * 0.3);
        float glint = pow(1.0 - min(1.0, abs(a - b) * 2.0), 5.0) * smoothstep(0.25, 0.7, a);
        float low = 1.0 - normalize(eye).y;
        gl_FragColor = vec4(mix(deep, bright, glint * 0.5 + low * 0.22), fade * (0.55 + 0.3 * glint + 0.2 * low));
        #include <colorspace_fragment> }`,
  });
}

const FLOOR = -0.288; // the lowest place of the front basin
const FULL = -0.222; // just under its rim

function Water({ course }: { course: RefObject<Course> }) {
  const { material, lines } = useMemo(streams, []);
  const surface = useMemo(pool, []);
  const front = useRef<Mesh>(null);
  const back = useRef<Mesh>(null);
  useEffect(() => () => { material.dispose(); surface.dispose(); lines.forEach((l) => l.dispose()); }, [material, surface, lines]);
  useFrame(({ clock }) => {
    const { at } = course.current;
    const fade = 1 - MathUtils.smoothstep(at, 4.45, 4.9); // the statue leaves the temple, and the water stops
    material.uniforms.poured!.value = MathUtils.clamp(0.17 + at * 0.25, 0, 1.03);
    material.uniforms.clock!.value = surface.uniforms.clock!.value = clock.elapsedTime;
    material.uniforms.fade!.value = fade;
    const filled = MathUtils.smoothstep(at, 2.9, 4.0);
    surface.uniforms.fade!.value = fade * Math.min(1, filled * 6);
    for (const sheet of [front.current, back.current]) {
      if (!sheet) continue;
      sheet.position.y = MathUtils.lerp(FLOOR, FULL, filled);
      sheet.visible = filled > 0.01 && fade > 0.01;
    }
  });
  // Flat sheets: the stone itself hides everything that lies above the water, so the basins get their own shape.
  return (
    <>
      {lines.map((l, i) => <mesh key={i} geometry={l} material={material} renderOrder={2} />)}
      <mesh ref={front} position={[0, FLOOR, 0.415]} rotation-x={-Math.PI / 2} material={surface} renderOrder={1} visible={false}>
        <planeGeometry args={[0.66, 0.27]} />
      </mesh>
      <mesh ref={back} position={[0, FLOOR, -0.145]} rotation-x={-Math.PI / 2} material={surface} renderOrder={1} visible={false}>
        <planeGeometry args={[0.66, 0.84]} />
      </mesh>
    </>
  );
}

/** Fewer pixels when this device cannot keep up, down to 0.75 for each point of the screen. */
function KeepUp() {
  const setDpr = useThree((s) => s.setDpr);
  const seen = useRef({ frames: 0, time: 0 });
  useFrame(({ gl }, delta) => {
    const s = seen.current;
    if (delta > 0.2) return; // the page was still, or in another tab
    s.frames++;
    s.time += delta;
    if (s.frames < 40) return;
    if (s.time / s.frames > 0.024 && gl.getPixelRatio() > 0.76) setDpr(Math.max(0.75, gl.getPixelRatio() * 0.8));
    s.frames = s.time = 0;
  });
  return null;
}

function Eye({ course, side }: { course: RefObject<Course>; side: 1 | -1 }) {
  const lamp = useRef<DirectionalLight>(null);
  const now = useRef({ at: 0, spin: 0, lamp: 0 });
  const target = useRef(new Vector3());
  const { invalidate } = useThree();
  useFrame(({ camera, size }, delta) => {
    const wanted = course.current;
    const n = now.current;
    const step = wanted.still ? 1 : 1 - Math.exp(-Math.min(delta, 0.05) * 5);
    n.at += ((wanted.still ? Math.round(wanted.at) : wanted.at) - n.at) * step;
    n.spin += (wanted.spin - n.spin) * step;
    n.lamp += (wanted.lamp - n.lamp) * step;

    const first = MathUtils.clamp(Math.floor(n.at), 0, views.length - 1);
    const a = views[first]!;
    const b = views[Math.min(first + 1, views.length - 1)]!;
    const t = ease(n.at - first);
    target.current.lerpVectors(a.target, b.target, t);
    const wide = size.width >= 900;
    const back = wide ? 1 : MathUtils.clamp(0.95 / (size.width / size.height), 1, 1.9);
    const eye = new Spherical(
      MathUtils.lerp(a.eye.radius, b.eye.radius, t) * back, MathUtils.lerp(a.eye.phi, b.eye.phi, t),
      mixAngle(a.eye.theta, b.eye.theta, t) + n.spin,
    );
    camera.position.setFromSpherical(eye).add(target.current);
    camera.lookAt(target.current);
    // The words stand beside the statue on a wide screen, and under it on a phone.
    (camera as PerspectiveCamera).setViewOffset(
      size.width, size.height, wide ? -side * size.width * 0.165 : 0, wide ? 0 : size.height * 0.2, size.width, size.height,
    );
    lamp.current?.position.setFromSphericalCoords(
      4, MathUtils.lerp(a.lamp.phi, b.lamp.phi, t), mixAngle(a.lamp.theta, b.lamp.theta, t) + n.spin + MathUtils.degToRad(n.lamp),
    );

    const moving = Math.abs(n.at - wanted.at) + Math.abs(n.spin - wanted.spin) + Math.abs(n.lamp - wanted.lamp) / 90 > 0.0008;
    if (!wanted.still && (moving || n.at < 4.9)) invalidate(); // water keeps running while it is in view
  });
  return <><hemisphereLight args={["#f3fbff", "#9a8f80", 3.2]} /><directionalLight ref={lamp} color="#fff4e2" intensity={6} /></>;
}

export default function JourneyScene({ data, course, wake, side, onReady, onError }: {
  data: ArrayBuffer; course: RefObject<Course>; wake: RefObject<(() => void) | null>; side: 1 | -1; onReady: () => void; onError: () => void;
}) {
  return (
    <Canvas
      flat frameloop="demand" dpr={[1, 2]} gl={{ antialias: true, alpha: true }}
      camera={{ fov: 30, near: 0.05, far: 30 }}
      onCreated={({ gl, invalidate }) => {
        wake.current = () => invalidate();
        gl.domElement.addEventListener("webglcontextlost", onError, { once: true });
      }}
    >
      <Eye course={course} side={side} />
      <Statue data={data} onReady={onReady} onError={onError} />
      <Water course={course} />
      <KeepUp />
    </Canvas>
  );
}
