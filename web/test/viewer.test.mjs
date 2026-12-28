// Starts its own copy of the page with a test shape, so the real model is never touched.
// Needs `npm run build` and the running API.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { appendFileSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, before, test } from "node:test";
import { prepare } from "../scripts/model.mjs";
import { testShape } from "./shape.mjs";

const API = process.env.NILOTHEA_API ?? "http://127.0.0.1:8010";
const SITE = "http://127.0.0.1:3055";
const MODEL = "ent_model_w302";
let folder, page, engine, rights = true;

before(async () => {
  folder = mkdtempSync(path.join(tmpdir(), "nilothea-"));
  writeFileSync(path.join(folder, "shape.glb"), await testShape({ steps: 40, license: "CC-BY-4.0" }));
  await prepare(path.join(folder, "shape.glb"), folder);
  writeFileSync(path.join(folder, `${MODEL}.points.json`), JSON.stringify([
    { claim: "clm_je_stela", at: [0, 0, 0.7] }, { claim: "clm_not_public", at: [0, 0, 1] }, { claim: "clm_je_use", at: "wrong" },
  ]));
  // The real engine, except that the right to display can be withdrawn.
  engine = createServer(async (request, response) => {
    const answer = await fetch(API + request.url);
    const text = await answer.text();
    response.writeHead(answer.status, { "Content-Type": "application/json" });
    response.end(rights ? text : text.replaceAll('"may_display":true', '"may_display":false'));
  }).listen(0, "127.0.0.1");
  await new Promise((done) => engine.once("listening", done));
  page = spawn(process.execPath, ["node_modules/next/dist/bin/next", "start", "-p", "3055", "-H", "127.0.0.1"], {
    stdio: "ignore",
    env: { ...process.env, NEXT_TELEMETRY_DISABLED: "1", NILOTHEA_MODELS: folder, NILOTHEA_API: `http://127.0.0.1:${engine.address().port}` },
  });
  for (let i = 0; i < 100; i++) {
    if (await fetch(`${SITE}/icon.svg`).then((r) => r.ok, () => false)) return;
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error("the page did not start");
});
after(() => {
  page?.kill();
  engine?.close();
  engine?.closeAllConnections();
  rmSync(folder, { recursive: true, force: true });
});

const file = (id = MODEL, headers = {}) => fetch(`${SITE}/en/objects/${id}/model`, { headers });
const html = async (lang = "en") => (await (await fetch(`${SITE}/${lang}/objects/ent_je46341`)).text()).replace(/<!-- -->/g, "");

test("the viewer says it is a cast, credits the owner and lists our changes", async () => {
  for (const [lang, cast, change] of [["en", "plaster cast", "What we changed"], ["ar", "قالب الجبس", "ما غيّرناه"], ["de", "Gipsabguss", "Unsere Änderungen"]]) {
    const section = (await html(lang)).match(/<section class="model"[\s\S]*?<\/section>/)[0];
    for (const words of [cast, change, "Djedher the Saviour (W302 combined)", "The Egypt Centre", "licenses/by/4.0", "viewer-closed"]) {
      assert.ok(section.includes(words), `${lang}: ${words}`);
    }
  }
});

test("a point without a public statement is not offered", async () => {
  const text = await html();
  assert.ok(text.includes("clm_je_stela"));
  assert.equal(text.includes("clm_not_public"), false);
});

test("the file is served once, and only for the model itself", async () => {
  const first = await file();
  assert.equal(first.status, 200);
  assert.equal(Buffer.from(await first.arrayBuffer()).subarray(0, 4).toString(), "glTF");
  assert.equal((await file(MODEL, { "If-None-Match": first.headers.get("etag") })).status, 304);
  const light = await fetch(`${SITE}/en/objects/${MODEL}/model?light`);
  assert.equal(light.status, 200);
  assert.equal(light.headers.get("etag") === first.headers.get("etag"), false, "phones get their own copy");
  for (const id of ["ent_je46341", "ent_nothing", "..%2F..%2Fpackage"]) assert.equal((await file(id)).status, 404, id);
});

test("when the right to display is withdrawn, the model stops at once", async () => {
  rights = false;
  assert.equal((await file()).status, 404);
  const text = await html();
  assert.ok(text.includes("because of its licence"));
  assert.equal(text.includes("viewer-closed"), false);
  rights = true;
  assert.equal((await file()).status, 200);
});

test("a file that was changed after preparation is not shown", async () => {
  appendFileSync(path.join(folder, `${MODEL}.glb`), "x");
  assert.equal((await file()).status, 404);
  assert.ok((await html()).includes("not available on this page"));
});
