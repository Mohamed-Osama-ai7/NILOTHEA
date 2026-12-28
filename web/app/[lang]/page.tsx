import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Ask } from "@/components/Ask";
import { JourneyStage, Lamp } from "@/components/JourneyStage";
import { Entries, Statement } from "@/components/Statement";
import { TopBar } from "@/components/TopBar";
import { getModels, getRecord, type Claim, type Disagreement } from "@/lib/api";
import { ask } from "@/lib/ask";
import { entries } from "@/lib/groups";
import { MAIN_OBJECT, direction, isLang } from "@/lib/lang";
import { preparedModel } from "@/lib/model";
import { STOPS, type StopId } from "@/lib/stops";
import { TEXT } from "@/lib/text";

type Props = { params: Promise<{ lang: string }> };
const RECORDS = [MAIN_OBJECT, "ent_djedhor", "ent_oim_e10589", "ent_cast_1933"];
const MODEL = "ent_model_w302";

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang } = await params;
  return isLang(lang) ? { title: TEXT[lang].j.title, description: TEXT[lang].j.lead } : {};
}

export default async function Journey({ params }: Props) {
  const { lang } = await params;
  if (!isLang(lang)) notFound();
  const [records, models] = await Promise.all([
    Promise.all(RECORDS.map((id) => getRecord(id, lang))), getModels(MAIN_OBJECT, lang),
  ]);
  const claims = new Map(records.flatMap((r) => r?.claims ?? []).map((c): [string, Claim] => [c.claim_id, c]));
  const differ: Disagreement[] = records.flatMap((r) => r?.disagreements ?? []);
  const model = models?.find((m) => m.model.id === MODEL && m.may_display);
  const [full, light] = model ? await Promise.all([preparedModel(MODEL), preparedModel(MODEL, true)]) : [];
  const publisher = model?.claims.flatMap((c) => c.citations).find((c) => new URL(c.url).hostname.endsWith("sketchfab.com"));
  const t = TEXT[lang];
  const { j } = t;
  const title = (id: StopId) => (id === "pour" ? j.title : j[id]);

  return (
    <>
      <TopBar lang={lang} path="" here="journey" />
      <main id="content" className="journey">
        <div className="stops">
          {full && light ? (
            <JourneyStage
              full={{ src: `/${lang}/objects/${MODEL}/model`, bytes: full.copy.bytes }}
              light={{ src: `/${lang}/objects/${MODEL}/model?light`, bytes: light.copy.bytes }}
              side={direction(lang) === "rtl" ? -1 : 1} t={j}
            />
          ) : null}
          <nav className="course" aria-label={t.journey}>
            <ol>
              {STOPS.map((s) => <li key={s.id}><a href={`#${s.id}`}>{j.names[s.id]}</a></li>)}
              <li><a href="#ask">{t.ask}</a></li>
            </ol>
          </nav>
          {STOPS.map((s, i) => {
            const shown = s.claims.flatMap((id) => claims.get(id) ?? []);
            const Heading = i ? "h2" : "h1";
            return (
              <section key={s.id} id={s.id} className={`stop stop-${s.id}`} aria-labelledby={`${s.id}-title`}>
                {model ? <img className="still" src={`/stills/${s.id}.webp`} alt="" width={900} height={900} loading={i ? "lazy" : "eager"} fetchPriority={i ? "auto" : "high"} /> : null}
                <div className="panel">
                  <Heading id={`${s.id}-title`}>{title(s.id)}</Heading>
                  {s.id === "pour" ? (
                    <>
                      <p className="lead">{j.lead}</p>
                      {model ? (
                        <p className="small">
                          {j.scan}{" "}
                          {publisher ? <a href={publisher.url} target="_blank" rel="noreferrer noopener">{j.credit}</a> : j.credit},{" "}
                          <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="license noreferrer noopener"><bdi>{model.licence}</bdi></a>.
                        </p>
                      ) : null}
                    </>
                  ) : null}
                  {s.id === "pieces" ? (
                    <ul className="three">
                      {shown.map((c) => {
                        const nature = records.find((r) => r?.record.id === c.subject)?.record.nature;
                        return (
                          <li key={c.claim_id}>
                            {nature ? <p className={`nature ${nature}`}>{t.nature[nature]}</p> : null}
                            <Statement claim={c} t={t} />
                          </li>
                        );
                      })}
                    </ul>
                  ) : <Entries list={entries(shown, differ)} t={t} />}
                  {s.id === "words" && model ? <Lamp label={j.lamp} /> : null}
                  {s.id === "basin" && model ? <p className="small only-live">{j.waterNote}</p> : null}
                </div>
              </section>
            );
          })}
        </div>
        <section id="ask" className="deep">
          <Ask key={lang} action={ask.bind(null, lang, MAIN_OBJECT)} t={{
            askTitle: j.ask, askLabel: t.askLabel, askHint: t.askHint, ask: t.ask, asking: t.asking,
            tryThese: t.tryThese, suggestions: t.suggestions, youAsked: t.youAsked,
          }} />
          <div className="end">
            <Link className="button" href={`/${lang}/objects/${MAIN_OBJECT}`}>{j.all}</Link>
            <p className="draft">{t.draft}</p>
          </div>
        </section>
      </main>
    </>
  );
}
