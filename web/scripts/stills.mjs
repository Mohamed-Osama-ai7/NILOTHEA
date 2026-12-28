// Pictures of the prepared 3D model, drawn on this computer: node scripts/stills.mjs OUT_FOLDER VIEWS.json
//
// They stand in for the 3D scene while it loads, on printed pages, and where a browser cannot draw 3D.
// VIEWS.json: { "name": { "from": [x,y,z], "to": [x,y,z], "fov": 30, "size": [w,h], "light": [x,y,z] } }
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import http from "node:http";
import { stripTypeScriptTypes } from "node:module";
import os from "node:os";
import path from "node:path";
import sharp from "sharp";

const WEB = path.resolve(import.meta.dirname, "..");
const [out, viewsFile, model = path.join(WEB, "model", "ent_model_w302.glb")] = process.argv.slice(2);
const views = JSON.parse(readFileSync(viewsFile, "utf8"));
const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from "three";
import { GLTFLoader } from "/three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "/three/examples/jsm/libs/meshopt_decoder.module.js";
import { dress, fit, lights } from "/look.js";
try {
  const views = await (await fetch("/views")).json();
  const { scene: object } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync("/model.glb");
  const scene = new T.Scene(); scene.add(fit(dress(object))); const lamp = lights(scene);
  const r = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  for (const [name, v] of Object.entries(views)) {
    const [w, h] = v.size ?? [1200, 1200]; r.setSize(w, h);
    const c = new T.PerspectiveCamera(v.fov ?? 30, w / h, 0.02, 30);
    c.position.set(...v.from); c.lookAt(...v.to); lamp.position.set(...(v.light ?? [-2, 3, 3]));
    r.render(scene, c);
    await fetch("/save?" + name, { method: "POST", body: await new Promise((d) => r.domElement.toBlob(d, "image/png")) });
  }
  await fetch("/done");
} catch (e) { await fetch("/failed", { method: "POST", body: String(e.stack ?? e) }); }
</script>`;

const server = http.createServer(async (request, response) => {
  const url = new URL(request.url, "http://x");
  const body = Buffer.concat(await request.toArray());
  const send = (type, content) => response.writeHead(200, { "Content-Type": type }).end(content);
  if (url.pathname === "/") return send("text/html", page);
  if (url.pathname === "/views") return send("application/json", JSON.stringify(views));
  if (url.pathname === "/model.glb") return send("model/gltf-binary", readFileSync(model));
  if (url.pathname === "/look.js") return send("text/javascript", stripTypeScriptTypes(readFileSync(path.join(WEB, "lib", "look.ts"), "utf8"), { mode: "strip" }));
  if (url.pathname.startsWith("/three/")) {
    return send("text/javascript", readFileSync(path.join(WEB, "node_modules", path.normalize(url.pathname))));
  }
  if (url.pathname === "/save") {
    const file = path.join(out, `${url.search.slice(1)}.webp`);
    const { width, height, size } = await sharp(body).webp({ quality: 88, alphaQuality: 90 }).toFile(file);
    console.log(path.basename(file), `${width}x${height}`, `${Math.round(size / 1024)} KB`);
    return send("text/plain", "");
  }
  send("text/plain", "");
  if (url.pathname === "/failed") console.error(body.toString());
  if (url.pathname === "/done" || url.pathname === "/failed") { edge.kill(); server.close(); server.closeAllConnections(); }
});
let edge;
server.listen(0, "127.0.0.1", () => {
  edge = spawn(EDGE, ["--headless=new", "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader", "--no-first-run",
    `--user-data-dir=${mkdtempSync(path.join(os.tmpdir(), "stills-"))}`, `http://127.0.0.1:${server.address().port}/`], { stdio: "ignore" });
});
