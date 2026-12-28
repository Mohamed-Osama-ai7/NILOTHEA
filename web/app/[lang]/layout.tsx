import type { Metadata, Viewport } from "next";
import { notFound } from "next/navigation";
import type { ReactNode } from "react";
import { direction, isLang } from "@/lib/lang";
import { TEXT } from "@/lib/text";
import "../globals.css";

export const metadata: Metadata = {
  title: { default: "NILOTHEA", template: "%s | NILOTHEA" },
  robots: { index: false, follow: false }, // a draft: search engines should not keep it
};
export const viewport: Viewport = { themeColor: "#dcebe6", colorScheme: "light" };

export default async function Layout({ children, params }: { children: ReactNode; params: Promise<{ lang: string }> }) {
  const { lang } = await params;
  if (!isLang(lang)) notFound();
  return (
    <html lang={lang} dir={direction(lang)}>
      <body>
        <a className="skip" href="#content">{TEXT[lang].skip}</a>
        {children}
      </body>
    </html>
  );
}
