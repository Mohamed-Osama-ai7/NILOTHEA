import Link from "next/link";
import { LANG_NAMES, LANGS, MAIN_OBJECT, type Lang } from "@/lib/lang";
import { TEXT } from "@/lib/text";

/** One language at a time: the menu names the others, each in its own words. It opens without scripts. */
export function TopBar({ lang, path, here }: { lang: Lang; path: string; here?: "journey" | "evidence" | "objects" }) {
  const t = TEXT[lang];
  return (
    <header className="bar">
      <Link href={`/${lang}`} className="brand" lang="en" dir="ltr">NILOTHEA</Link>
      <nav aria-label="NILOTHEA">
        <Link href={`/${lang}`} aria-current={here === "journey" ? "page" : undefined}>{t.journey}</Link>
        <Link href={`/${lang}/objects/${MAIN_OBJECT}`} aria-current={here === "evidence" ? "page" : undefined}>{t.evidenceNav}</Link>
        <Link href={`/${lang}/objects`} aria-current={here === "objects" ? "page" : undefined}>{t.objectsNav}</Link>
      </nav>
      <details className="languages" name="menu">
        <summary>
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
            <path d="M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M3 12h18M12 3c3 3 3.5 6 3.5 9s-.5 6-3.5 9c-3-3-3.5-6-3.5-9s.5-6 3.5-9" fill="none" stroke="currentColor" strokeWidth="1.6" />
          </svg>
          <span className="hidden">{t.language}: </span><span className="now">{LANG_NAMES[lang]}</span>
        </summary>
        <ul>
          {LANGS.map((l) => (
            <li key={l}>
              <a href={`/${l}${path}`} lang={l} hrefLang={l} dir={l === "ar" ? "rtl" : "ltr"} aria-current={l === lang ? "true" : undefined}>{LANG_NAMES[l]}</a>
            </li>
          ))}
        </ul>
      </details>
    </header>
  );
}
