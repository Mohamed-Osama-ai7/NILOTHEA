import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense, cache } from "react";
import { Ask } from "@/components/Ask";
import { ModelSection } from "@/components/ModelSection";
import { Entries, Statement } from "@/components/Statement";
import { Story } from "@/components/Story";
import { DIAGRAM_CLAIMS, StatueDiagram } from "@/components/StatueDiagram";
import { TopBar } from "@/components/TopBar";
import { getGaps, getLinks, getModels, getQuestions, getRecord, type Claim, type Ref } from "@/lib/api";
import { ask } from "@/lib/ask";
import { grouped } from "@/lib/groups";
import { MAIN_OBJECT, isLang } from "@/lib/lang";
import { preparedModel } from "@/lib/model";
import { TEXT } from "@/lib/text";

type Props = { params: Promise<{ lang: string; id: string }> };
const load = cache(getRecord);

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang, id } = await params;
  if (!isLang(lang)) return {};
  const page = await load(id, lang).catch(() => null);
  return page ? { title: page.record.labels[lang] } : {};
}

export default async function ObjectPage({ params }: Props) {
  const { lang, id } = await params;
  if (!isLang(lang)) notFound();
  const [page, links, models, gaps, questions] = await Promise.all([
    load(id, lang), getLinks(id, lang), getModels(id, lang), getGaps(id), getQuestions(id, lang),
  ]);
  if (!page) notFound();

  const t = TEXT[lang];
  const { record } = page;
  // The scan opens the statue's page. Our drawing takes its place only when the scan cannot be shown.
  const scan = id === MAIN_OBJECT ? models?.find((m) => m.may_display && m.model.id === "ent_model_w302") : undefined;
  const scanned = scan && (await preparedModel(scan.model.id)) ? scan : null;
  const drawn = id === MAIN_OBJECT && !scanned;
  const own = new Set([id, ...page.parts.map((p) => p.id)]);
  const facts = page.claims.filter((c) => !(drawn && DIAGRAM_CLAIMS.has(c.claim_id)));
  const known = new Map((links?.records ?? []).map((r) => [r.id, r]));
  const other = (c: Claim) => known.get(own.has(c.subject) && c.object ? c.object : c.subject);
  const linked = (links?.links ?? []).flatMap((claim) => {
    const to = other(claim);
    return to && !own.has(to.id) ? [{ claim, to }] : [];
  });
  const pieces = new Map<string, { to: Ref; claims: Claim[] }>();
  const others = new Map<string, Ref>();
  for (const { claim, to } of linked) {
    if (to.nature) pieces.set(to.id, { to, claims: [...(pieces.get(to.id)?.claims ?? []), claim] });
    else others.set(to.id, to);
  }

  const unknown = (gaps ?? []).filter((g) => g.gap === "no_claim");

  return (
    <>
      <TopBar lang={lang} path={`/objects/${id}`} here="evidence" />
      <main id="content">
        <div className="title">
          <h1>{record.labels[lang]}</h1>
          {record.nature ? <p className={`nature ${record.nature}`}>{t.nature[record.nature]}</p> : null}
        </div>
        {page.claims.some((c) => c.review !== "REVIEWED") ? <p className="draft">{t.draft}</p> : null}
        <Suspense><Story id={id} lang={lang} t={t} /></Suspense>

        {scanned ? <ModelSection model={scanned} lang={lang} t={t} /> : null}
        {drawn ? <StatueDiagram claims={page.claims} t={t} /> : null}
        <Ask key={`${lang}-${id}`} action={ask.bind(null, lang, id)} t={{
          askTitle: t.askTitle, askLabel: t.askLabel, askHint: t.askHint, ask: t.ask, asking: t.asking,
          tryThese: t.tryThese, suggestions: id === MAIN_OBJECT ? t.suggestions : (questions ?? []).slice(0, 5), youAsked: t.youAsked,
        }} />

        <section className="facts" aria-labelledby="facts-title">
          <h2 id="facts-title">{t.facts}</h2>
          {facts.length ? grouped(facts, page.disagreements, record.type === "person").map((g) => (
            <section key={g.name} className="group">
              <h3>{t.groups[g.name]}</h3>
              <div><Entries list={g.entries} t={t} /></div>
            </section>
          )) : <p>{t.noFacts}</p>}
        </section>

        {unknown.length ? (
          <section aria-labelledby="missing-title">
            <h2 id="missing-title">{t.missing.title}</h2>
            <p>{t.missing.intro}</p>
            <ul className="unknown">{unknown.map((g) => <li key={g.property}>{t.missing.basics[g.property] ?? g.property}</li>)}</ul>
          </section>
        ) : null}

        <section aria-labelledby="related-title">
          <h2 id="related-title">{t.related}</h2>
          {pieces.size ? (
            <ul className="pieces">
              {[...pieces.values()].map(({ to, claims }) => (
                <li key={to.id} className={to.nature ?? ""}>
                  <h3><Link href={`/${lang}/objects/${to.id}`}>{to.label}</Link></h3>
                  <p className={`nature ${to.nature}`}>{t.nature[to.nature!]}</p>
                  {claims.map((c) => <Statement key={c.claim_id} claim={c} t={t} />)}
                </li>
              ))}
            </ul>
          ) : <p>{t.noLinks}</p>}
          {others.size ? (
            <>
              <h3>{t.linked}</h3>
              <ul className="chips">
                {[...others.values()].map((r) => <li key={r.id}><Link href={`/${lang}/objects/${r.id}`}>{r.label}</Link></li>)}
              </ul>
            </>
          ) : null}
        </section>

        {models?.filter((m) => m !== scanned).map((m) => <ModelSection key={m.model.id} model={m} lang={lang} t={t} />)}
      </main>
      <footer>
        {Object.keys(record.identifiers).length ? <p>{t.numbers}: <bdi>{Object.values(record.identifiers).join(", ")}</bdi></p> : null}
        <p><Link href={`/${lang}/objects/${id}/label`}>{t.label}</Link></p>
      </footer>
    </>
  );
}
