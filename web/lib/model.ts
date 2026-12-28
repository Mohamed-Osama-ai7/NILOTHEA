import "server-only";
import { createHash } from "node:crypto";
import { readFile, stat } from "node:fs/promises";
import path from "node:path";

const FOLDER = process.env.NILOTHEA_MODELS ?? path.join(process.cwd(), "model");

export type Point = { claim: string; at: [number, number, number] };
type Copy = { sha256: string; bytes: number; faces: number; texture: number };
type Prepared = { original: { faces: number }; prepared: Copy; light?: Copy };

const checked = new Map<string, string>(); // file and time of change -> checksum

const isPoint = (p: unknown): p is Point => {
  const { claim, at } = (p ?? {}) as Partial<Point>;
  return typeof claim === "string" && Array.isArray(at) && at.length === 3 && at.every(Number.isFinite);
};

/** The model file, only if it is still exactly the one that was prepared. `light` is the copy for phones. */
export async function preparedModel(id: string, light = false) {
  if (!/^[a-z0-9_]+$/.test(id)) return null;
  try {
    const info = JSON.parse(await readFile(path.join(FOLDER, `${id}.json`), "utf8")) as Prepared;
    const copy = light && info.light ? info.light : info.prepared;
    const file = path.join(FOLDER, `${id}${copy === info.light ? ".light" : ""}.glb`);
    const key = `${file} ${(await stat(file)).mtimeMs}`;
    if (!checked.has(key)) checked.set(key, createHash("sha256").update(await readFile(file)).digest("hex"));
    if (checked.get(key) !== copy.sha256) {
      console.error(`${id}.glb is not the prepared file, so it is not shown`);
      return null;
    }
    const points: unknown = await readFile(path.join(FOLDER, `${id}.points.json`), "utf8").then(JSON.parse, () => []);
    return { file, copy, info, points: Array.isArray(points) ? points.filter(isPoint) : [] };
  } catch {
    return null;
  }
}
