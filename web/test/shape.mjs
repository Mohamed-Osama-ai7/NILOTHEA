// A bumpy test shape. It is plainly not a statue, so nobody can take it for one.
import { Document, NodeIO } from "@gltf-transform/core";
import sharp from "sharp";

export async function testShape({ steps = 607, license } = {}) {
  const row = steps + 1;
  const position = new Float32Array(row * row * 3), uv = new Float32Array(row * row * 2), index = new Uint32Array(steps * steps * 6);
  for (let y = 0, i = 0; y < row; y++) for (let x = 0; x < row; x++, i++) {
    const a = (x / steps) * Math.PI * 2, b = (y / steps) * Math.PI, r = 30 + Math.sin(a * 9) * Math.sin(b * 11) * 2;
    position.set([r * Math.sin(b) * Math.sin(a) + 100, r * Math.cos(b) * 1.4, r * Math.sin(b) * Math.cos(a)], i * 3);
    uv.set([x / steps, y / steps], i * 2);
  }
  for (let y = 0, i = 0; y < steps; y++) for (let x = 0; x < steps; x++, i += 6) {
    const p = y * row + x;
    index.set([p, p + row, p + 1, p + 1, p + row, p + row + 1], i);
  }
  const picture = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="3000" height="3000"><rect width="3000" height="3000" fill="#c9b99a"/>' +
    Array.from({ length: 12 }, (_, i) => `<text x="${(i % 4) * 750 + 60}" y="${Math.floor(i / 4) * 900 + 700}" font-size="230" font-family="sans-serif" fill="#7a2020">TEST</text>`).join("") + "</svg>");
  const doc = new Document();
  const buffer = doc.createBuffer();
  if (license) doc.getRoot().getAsset().extras = { license };
  const texture = doc.createTexture().setImage(await sharp(picture).png().toBuffer()).setMimeType("image/png");
  const part = doc.createPrimitive()
    .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(position).setBuffer(buffer))
    .setAttribute("TEXCOORD_0", doc.createAccessor().setType("VEC2").setArray(uv).setBuffer(buffer))
    .setIndices(doc.createAccessor().setType("SCALAR").setArray(index).setBuffer(buffer))
    .setMaterial(doc.createMaterial().setBaseColorTexture(texture).setMetallicFactor(1));
  doc.createScene().addChild(doc.createNode().setMesh(doc.createMesh().addPrimitive(part)));
  return new NodeIO().writeBinary(doc);
}
