import type { Claim, Model } from "@/lib/api";
import { getRecord } from "@/lib/api";
import { MAIN_OBJECT, type Lang } from "@/lib/lang";
import { preparedModel } from "@/lib/model";
import type { Text } from "@/lib/text";
import { ModelViewer } from "./ModelViewer";
import { Statement } from "./Statement";
import { DIAGRAM_PART } from "./StatueDiagram";

export async function ModelSection({ model: m, lang, t }: { model: Model; lang: Lang; t: Text }) {
  const id = m.model.id;
  const publisher = m.claims.flatMap((c) => c.citations).find((c) => new URL(c.url).hostname.endsWith("sketchfab.com"));
  const [ready, light] = m.may_display ? await Promise.all([preparedModel(id), preparedModel(id, true)]) : [];
  const number = (n: number, digits = 0) => new Intl.NumberFormat(`${lang}-u-nu-latn`, { maximumFractionDigits: digits }).format(n);

  // A point is offered only while its statement is public.
  const claims = ready?.points.length ? ((await getRecord(MAIN_OBJECT, lang))?.claims ?? []) : [];
  const points = (ready?.points ?? []).flatMap((p) => {
    const claim: Claim | undefined = claims.find((c) => c.claim_id === p.claim);
    const part = DIAGRAM_PART.get(p.claim);
    return claim && part ? [{ id: p.claim, at: p.at, name: t.parts[part], text: <Statement claim={claim} t={t} /> }] : [];
  });

  return (
    <section className="model" aria-labelledby={`model-${id}`}>
      <h2 id={`model-${id}`}>{t.model}</h2>
      <p><strong>{m.note}</strong></p>
      {ready && light ? (
        <ModelViewer
          full={{ src: `/${lang}/objects/${id}/model`, bytes: ready.copy.bytes }} light={{ src: `/${lang}/objects/${id}/model?light`, bytes: light.copy.bytes }}
          size={`${number(light.copy.bytes / 1e6, 1)}–${number(ready.copy.bytes / 1e6, 1)} MB`} poster={id === "ent_model_w302" ? "/stills/pour.webp" : null}
          points={points} name={m.note} placing={process.env.NODE_ENV === "development"} t={t.viewer}
        />
      ) : <p>{m.may_display ? t.modelSoon : t.modelBlocked}</p>}
      {m.may_display && publisher ? (
        <>
          {ready ? null : <p><a className="button" href={publisher.url} target="_blank" rel="noreferrer noopener">{t.modelOpen}</a></p>}
          <p className="small">
            {ready ? <><a href={publisher.url} target="_blank" rel="noreferrer noopener">{t.modelPage}</a>. </> : null}
            <bdi>“{publisher.title}”, {publisher.institution}</bdi>,{" "}
            {m.licence === "CC BY 4.0"
              ? <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="license noreferrer noopener"><bdi>{m.licence}</bdi></a>
              : <bdi>{m.licence}</bdi>}.
          </p>
          {ready ? (
            <p className="small">
              {t.changes.replace("{from}", number(ready.info.original.faces)).replace("{to}", number((ready.info.light ?? ready.info.prepared).faces))}
            </p>
          ) : null}
        </>
      ) : <p className="small"><bdi>{m.attribution}</bdi></p>}
    </section>
  );
}
