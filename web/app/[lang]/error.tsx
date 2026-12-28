"use client";

import { useParams, useRouter } from "next/navigation";
import { startTransition } from "react";
import { isLang } from "@/lib/lang";
import { TEXT } from "@/lib/text";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const params = useParams<{ lang: string }>();
  const router = useRouter();
  const t = TEXT[isLang(params.lang) ? params.lang : "en"];
  return (
    <main id="content" className="plain">
      <h1>{t.errorTitle}</h1>
      <p>{t.error}</p>
      <button className="main" type="button" onClick={() => startTransition(() => { router.refresh(); reset(); })}>{t.retry}</button>
    </main>
  );
}
