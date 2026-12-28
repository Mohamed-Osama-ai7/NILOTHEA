// Prepares the downloaded 3D model for the page: npm run model -- C:\path\to\file.glb
//
// The download itself is only read. Two copies go to web/model/, with a record of every change, because the
// licence (CC BY 4.0) asks us to say what we changed. The first keeps every face and the full size of the
// photograph, only packed; the second is lighter, for phones.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, join, meshopt, prune, simplify, textureCompress, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";

const RECORD = "ent_model_w302";
const PUBLISHED_FACES = 736_916; // RESEARCH/evidence/sketchfab_w302/api_record_2026-12-25.json
const COPIES = {
  prepared: { suffix: "", faces: Infinity, texture: 4096, quality: 92 },
  light: { suffix: ".light", faces: 220_000, texture: 2048, quality: 86 },
};
const WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");

function faces(document) {
  let count = 0;
  for (const mesh of document.getRoot().listMeshes()) {
    for (const part of mesh.listPrimitives()) count += (part.getIndices() ?? part.getAttribute("POSITION")).getCount() / 3;
  }
  return Math.round(count);
}

/** The project's own check comes first: type, size, damage, and links to other sites. */
function intake(file) {
  const python = path.join(WEB, "..", ".venv", ...(process.platform === "win32" ? ["Scripts", "python.exe"] : ["bin", "python"]));
  const check = spawnSync(python, ["-B", "-m", "nilothea.ingestion.intake", file], { encoding: "utf8", cwd: path.join(WEB, "..") });
  if (check.status !== 0) throw new Error(`The file check refused this file:\n${check.stdout || check.stderr || check.error}`);
}

export async function prepare(file, out = path.join(WEB, "model")) {
  intake(path.resolve(file));
  const original = readFileSync(file);
  await Promise.all([MeshoptSimplifier.ready, MeshoptEncoder.ready]);
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
  const document = await io.readBinary(original);

  const inside = document.getRoot().getAsset().extras ?? {};
  if (inside.license && !/CC-BY-4\.0|licenses\/by\/4\.0/i.test(inside.license)) {
    throw new Error(`The file itself names another licence: ${inside.license}. Stop, and check the model page.`);
  }
  const before = faces(document);
  const notes = [];
  if (!inside.license) notes.push("The file names no licence inside. Check the model page by hand.");
  if (Math.abs(before - PUBLISHED_FACES) > PUBLISHED_FACES * 0.02) {
    notes.push(`The file has ${before} faces, the model page says ${PUBLISHED_FACES}. Make sure this is the right model.`);
  }

  const record = {
    record: RECORD,
    prepared_on: new Date().toISOString().slice(0, 10),
    original: { file: path.basename(file), sha256: sha256(original), bytes: original.length, faces: before, says: inside },
  };
  mkdirSync(out, { recursive: true });
  for (const [name, { suffix, faces: limit, texture, quality }] of Object.entries(COPIES)) {
    const copy = await io.readBinary(original);
    const steps = [dedup(), prune(), join(), weld()];
    if (before > limit) steps.push(simplify({ simplifier: MeshoptSimplifier, ratio: limit / before, error: 0.002 }));
    steps.push(
      textureCompress({ encoder: sharp, targetFormat: "webp", resize: [texture, texture], quality }),
      meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14 }),
    );
    await copy.transform(...steps);
    const bytes = await io.writeBinary(copy);
    writeFileSync(path.join(out, `${RECORD}${suffix}.glb`), bytes);
    record[name] = { sha256: sha256(bytes), bytes: bytes.length, faces: faces(copy), texture };
  }
  writeFileSync(path.join(out, `${RECORD}.json`), JSON.stringify(record, null, 2) + "\n");
  return { record, notes };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [file] = process.argv.slice(2);
  if (!file) {
    console.error("Usage: npm run model -- FILE.glb");
    process.exit(2);
  }
  try {
    const { record, notes } = await prepare(path.resolve(process.env.INIT_CWD ?? ".", file));
    const mb = (n) => (n / 1e6).toFixed(1) + " MB";
    console.log(`${mb(record.original.bytes)}, ${record.original.faces} faces -> ${mb(record.prepared.bytes)}, ${record.prepared.faces} faces`);
    for (const note of notes) console.log(`CHECK: ${note}`);
  } catch (error) {
    console.error(error.message);
    process.exit(1);
  }
}
