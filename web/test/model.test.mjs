// Checks the preparation of the 3D file on a test shape. Needs no running program.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import { prepare } from "../scripts/model.mjs";
import { testShape } from "./shape.mjs";

let folder;
before(() => { folder = mkdtempSync(path.join(tmpdir(), "nilothea-")); });
after(() => rmSync(folder, { recursive: true, force: true }));

async function put(name, options) {
  const file = path.join(folder, name);
  writeFileSync(file, await testShape(options));
  return file;
}

test("every face is kept, phones get a lighter copy, and every change is recorded", async () => {
  const file = await put("large.glb", { license: "CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/)" });
  const before = readFileSync(file);
  const out = path.join(folder, "out");
  const { record, notes } = await prepare(file, out);
  const light = readFileSync(path.join(out, "ent_model_w302.glb"));
  assert.deepEqual(notes, []);
  assert.ok(record.original.faces > 700_000 && record.prepared.faces > record.original.faces * 0.999, JSON.stringify(record));
  assert.ok(record.light.faces <= 225_000 && record.light.bytes < record.prepared.bytes, JSON.stringify(record.light));
  assert.ok(light.length < 6e6, `${light.length} bytes`);
  assert.equal(createHash("sha256").update(light).digest("hex"), JSON.parse(readFileSync(path.join(out, "ent_model_w302.json"), "utf8")).prepared.sha256);
  assert.ok(before.equals(readFileSync(file)), "the download must stay as it was");
});

test("a file that names another licence is refused", async () => {
  const file = await put("other.glb", { steps: 20, license: "CC-BY-NC-4.0 (http://creativecommons.org/licenses/by-nc/4.0/)" });
  const out = path.join(folder, "refused");
  await assert.rejects(prepare(file, out), /another licence/);
  assert.equal(readdirSync(folder).includes("refused"), false);
});

test("the wrong model, or one without a licence inside, asks for a check by hand", async () => {
  const { notes } = await prepare(await put("small.glb", { steps: 20 }), path.join(folder, "small"));
  assert.equal(notes.length, 2);
});

test("a damaged file is refused", async () => {
  const file = path.join(folder, "bad.glb");
  writeFileSync(file, "glTF but nothing else");
  await assert.rejects(prepare(file, path.join(folder, "bad")), /refused/);
});
