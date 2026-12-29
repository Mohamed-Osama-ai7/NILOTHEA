import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Statement } from "@/components/Statement";
import { TopBar } from "@/components/TopBar";
import { getObjects, type InTime } from "@/lib/api";
import { isLang, type Lang } from "@/lib/lang";
import { TEXT, type Text } from "@/lib/text";

type Props = { params: Promise<{ lang: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang } = await params;
  return isLang(lang) ? { title: TEXT[lang].time.title } : {};
}

const span = (first: number, last: number, t: Text) => {
  const range = first === last ? `${Math.abs(first)}` : `${Math.abs(first)}\u2013${Math.abs(last)}`;
  return last < 0 ? t.time.bc.replace("{y}", range) : range;
};

/** Years between two dates. There is no year zero, so crossing it takes one off. */
const between = (end: number, start: number) => start - end - (end < 0 && start > 0 ? 1 : 0);

/** Every object we hold, oldest first. It is built from the records alone: no object has code of its own. */
export default async function Objects({ params }: Props) {
  const { lang } = await params;
  if (!isLang(lang)) notFound();
  const t = TEXT[lang];
  const all = await getObjects(lang);
  const dated = all.filter((o) => o.dates.length);
  const undated = all.filter((o) => !o.dates.length);
  let reached: number | null = null;

  return (
    <>
      <TopBar lang={lang} path="/objects" here="objects" />
      <main id="content">
        <div className="title">
          <h1>{t.time.title}</h1>
          <p>{t.time.note}</p>
        </div>
        <ol className="time">
          {dated.map((o) => {
            const first = Math.min(...o.dates.map((d) => d.first));
            const gap = reached === null ? 0 : between(reached, first);
            reached = Math.max(reached ?? first, ...o.dates.map((d) => d.last));
            return (
              <li key={o.record.id} className={o.record.nature ?? ""}>
                {gap >= 100 ? <p className="later">{t.time.later.replace("{n}", (Math.round(gap / 10) * 10).toLocaleString(numbers(lang)))}</p> : null}
                <Entry item={o} lang={lang} t={t} />
              </li>
            );
          })}
        </ol>
        {undated.length ? (
          <section aria-labelledby="undated-title">
            <h2 id="undated-title">{t.time.noDate}</h2>
            <ul className="chips">
              {undated.map(({ record }) => <li key={record.id}><Link href={`/${lang}/objects/${record.id}`}>{record.label}</Link></li>)}
            </ul>
          </section>
        ) : null}
      </main>
    </>
  );
}

/** The pages write numbers with 0 to 9 in every language, as the sources do. */
const numbers = (lang: Lang) => (lang === "ar" ? "ar-u-nu-latn" : lang);

function Entry({ item: { record, dates }, lang, t }: { item: InTime; lang: Lang; t: Text }) {
  const spans = [...new Set(dates.map((d) => span(d.first, d.last, t)))];
  return (
    <article>
      {spans.map((s) => <p key={s} className="years">{s}</p>)}
      <h2><Link href={`/${lang}/objects/${record.id}`}>{record.label}</Link></h2>
      {record.nature ? <p className={`nature ${record.nature}`}>{t.nature[record.nature]}</p> : null}
      {dates.map((d) => <Statement key={d.claim.claim_id} claim={d.claim} t={t} />)}
    </article>
  );
}
