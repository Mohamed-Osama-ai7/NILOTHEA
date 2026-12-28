import { readFile } from "node:fs/promises";
import { getModels } from "@/lib/api";
import { preparedModel } from "@/lib/model";

/** Asks the engine about the rights each time, so a model whose licence is withdrawn stops at once. */
export async function GET(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const known = await getModels(id, "en").catch(() => null);
  const allowed = known?.some((m) => m.model.id === id && m.may_display);
  const model = allowed ? await preparedModel(id, new URL(request.url).searchParams.has("light")) : null;
  if (!model) return new Response(null, { status: 404 });

  const headers = { ETag: `"${model.copy.sha256}"`, "Cache-Control": "private, no-cache" };
  if (request.headers.get("if-none-match") === headers.ETag) return new Response(null, { status: 304, headers });
  const body = await readFile(model.file);
  return new Response(body, {
    headers: { ...headers, "Content-Type": "model/gltf-binary", "Content-Length": String(body.length) },
  });
}
