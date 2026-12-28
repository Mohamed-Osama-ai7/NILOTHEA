"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useImperativeHandle, useRef, useState, type Ref } from "react";
import { Spherical, Vector3, type DirectionalLight, type Object3D } from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { loadModel, release } from "@/lib/load";
import { dress, fit } from "@/lib/look";

export type Place = { id: string; at: [number, number, number] };
export type Moves = { turn(across: number, up: number): void; closer(by: number): void; reset(): void; face(at: Place["at"]): void };

const START = new Spherical(3.1, Math.PI * 0.42, 0);

function Model({ data, onReady, onError, onPlace }: {
  data: ArrayBuffer; onReady: () => void; onError: () => void; onPlace?: (at: Place["at"]) => void;
}) {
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
        events.current.onReady();
        invalidate();
      },
      () => { if (!gone) events.current.onError(); },
    );
    return () => { gone = true; if (mine) release(mine); };
  }, [data, invalidate]);

  if (!object) return null;
  return (
    <primitive object={object} onClick={onPlace && ((e: { delta: number; point: Vector3 }) => {
      if (e.delta < 4) onPlace(e.point.toArray().map((n) => Math.round(n * 1000) / 1000) as Place["at"]);
    })} />
  );
}

function Rig({ moves, light }: { moves: Ref<Moves>; light: number }) {
  const { camera, gl, invalidate } = useThree();
  const controls = useRef<OrbitControls | null>(null);
  const lamp = useRef<DirectionalLight>(null);

  useEffect(() => {
    const c = new OrbitControls(camera, gl.domElement);
    c.enablePan = false;
    c.minDistance = 1.25;
    c.maxDistance = 4.5;
    gl.domElement.style.touchAction = "pan-y"; // one finger up or down still scrolls the page
    c.addEventListener("change", () => invalidate());
    controls.current = c;
    return () => c.dispose();
  }, [camera, gl, invalidate]);

  useImperativeHandle(moves, () => {
    const go = (change: (s: Spherical) => void) => {
      const s = new Spherical().setFromVector3(camera.position);
      change(s);
      s.radius = Math.min(4.5, Math.max(1.25, s.radius));
      camera.position.setFromSpherical(s.makeSafe());
      controls.current?.update();
      invalidate();
    };
    return {
      turn: (across, up) => go((s) => { s.theta += across; s.phi += up; }),
      closer: (by) => go((s) => { s.radius *= by; }),
      reset: () => go((s) => s.copy(START)),
      face: (at) => go((s) => {
        const to = new Spherical().setFromVector3(new Vector3(...at));
        s.set(2.2, Math.min(Math.PI * 0.6, Math.max(Math.PI * 0.2, to.phi)), to.theta);
      }),
    };
  }, [camera, invalidate]);

  useEffect(() => invalidate(), [light, invalidate]);
  useFrame(() => {
    const { theta } = new Spherical().setFromVector3(camera.position);
    lamp.current?.position.setFromSphericalCoords(4, Math.PI * 0.36, theta + (light * Math.PI) / 180);
  });
  return <><hemisphereLight args={["#f3fbff", "#9a8f80", 3.2]} /><directionalLight ref={lamp} color="#fff4e2" intensity={6} /></>;
}

export default function ModelScene({ data, places, chosen, light, moves, onChoose, onReady, onError, onPlace }: {
  data: ArrayBuffer; places: Place[]; chosen: string | null; light: number; moves: Ref<Moves>;
  onChoose: (id: string) => void; onReady: () => void; onError: () => void; onPlace?: (at: Place["at"]) => void;
}) {
  return (
    <Canvas
      flat frameloop="demand" dpr={[1, 2]}
      camera={{ position: new Vector3().setFromSpherical(START), fov: 40, near: 0.05, far: 20 }}
      onCreated={({ gl }) => gl.domElement.addEventListener("webglcontextlost", onError, { once: true })}
    >
      <Rig moves={moves} light={light} />
      <Model data={data} onReady={onReady} onError={onError} onPlace={onPlace} />
      {places.map((p) => (
        <mesh key={p.id} position={p.at} onClick={(e) => { e.stopPropagation(); if (e.delta < 6) onChoose(p.id); }}>
          <sphereGeometry args={[p.id === chosen ? 0.034 : 0.026, 20, 14]} />
          <meshBasicMaterial color={p.id === chosen ? "#7a4e00" : "#0e6670"} />
        </mesh>
      ))}
    </Canvas>
  );
}
