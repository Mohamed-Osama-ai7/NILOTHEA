"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { MAIN_OBJECT, isLang } from "@/lib/lang";
import { TEXT } from "@/lib/text";

export default function NotFound() {
  const params = useParams<{ lang: string }>();
  const lang = isLang(params.lang) ? params.lang : "en";
  const t = TEXT[lang];
  return (
    <main id="content" className="plain">
      <h1>{t.notFoundTitle}</h1>
      <p>{t.notFound}</p>
      <p><Link className="button" href={`/${lang}/objects/${MAIN_OBJECT}`}>{t.toMain}</Link></p>
    </main>
  );
}
