import type { Metadata } from "next";
import Link from "next/link";
import { headers } from "next/headers";
import { notFound } from "next/navigation";
import { encode } from "uqr";
import { PrintButton } from "@/components/PrintButton";
import { TopBar } from "@/components/TopBar";
import { getRecord } from "@/lib/api";
import { MAIN_OBJECT, isLang } from "@/lib/lang";
import { TEXT } from "@/lib/text";

export async function generateMetadata({ params }: { params: Promise<{ lang: string }> }): Promise<Metadata> {
  const { lang } = await params;
  return isLang(lang) ? { title: TEXT[lang].labelTitle } : {};
}

/** A label to print. The code leads to the address without a language, so each phone opens its own. */
export default async function LabelPage({ params }: { params: Promise<{ lang: string; id: string }> }) {
  const { lang, id } = await params;
  if (!isLang(lang)) notFound();
  const page = await getRecord(id, lang);
  if (!page) notFound();
  const t = TEXT[lang];
  const site = process.env.NILOTHEA_SITE;
  const url = `${site ?? `http://${(await headers()).get("host")}`}${id === MAIN_OBJECT ? "/" : `/objects/${id}`}`;
  const { data, size } = encode(url, { border: 2 });
  const squares = data.flatMap((row, y) => row.flatMap((dark, x) => (dark ? [`M${x} ${y}h1v1h-1z`] : []))).join("");
  return (
    <>
      <TopBar lang={lang} path={`/objects/${id}/label`} />
      <main id="content" className="label-page">
        <h1 className="no-print">{t.labelTitle}</h1>
        <div className="label">
          <svg viewBox={`0 0 ${size} ${size}`} role="img" aria-label={`QR: ${url}`} shapeRendering="crispEdges">
            <path d={`M0 0h${size}v${size}H0z`} fill="#fff" /><path d={squares} fill="#000" />
          </svg>
          <div>
            <p className="label-name">{page.record.labels[lang]}</p>
            <p>{t.labelScan}</p>
            <p className="small" dir="ltr">NILOTHEA</p>
          </div>
        </div>
        {site ? null : <p className="draft no-print">{t.labelLocal}</p>}
        <p className="no-print actions"><PrintButton text={t.print} /> <Link href={`/${lang}/objects/${id}`}>{t.back}</Link></p>
      </main>
    </>
  );
}
