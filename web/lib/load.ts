import { Mesh, Texture, type Material, type Object3D } from "three";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

export const loadModel = async (data: ArrayBuffer): Promise<Object3D> =>
  (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data, "")).scene;

/** Gives the memory of the graphics card back. */
export function release(object: Object3D) {
  object.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    o.geometry.dispose();
    for (const m of (Array.isArray(o.material) ? o.material : [o.material]) as Material[]) {
      for (const value of Object.values(m)) if (value instanceof Texture) value.dispose();
      m.dispose();
    }
  });
}

/** Whether this browser can draw 3D at all. */
export function canDraw() {
  const context = document.createElement("canvas").getContext("webgl2");
  context?.getExtension("WEBGL_lose_context")?.loseContext();
  return Boolean(context);
}

/** A wide screen with enough memory gets every detail; the others get the lighter copy. */
export const strong = () => window.innerWidth >= 900 && ((navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 8) >= 8;

export async function download(src: string, bytes: number, signal: AbortSignal, onPercent: (percent: number) => void) {
  const response = await fetch(src, { signal });
  if (!response.ok || !response.body) throw new Error("The model did not arrive");
  const parts: Uint8Array<ArrayBuffer>[] = [];
  let got = 0;
  for (const reader = response.body.getReader(); ;) {
    const { done, value } = await reader.read();
    if (done) return new Blob(parts).arrayBuffer();
    parts.push(value);
    got += value.length;
    onPercent(Math.min(100, Math.round((got / bytes) * 100)));
  }
}
