import { NextResponse, type NextRequest } from "next/server";
import { isLang } from "@/lib/lang";

/** Sends visitors to their language, and allows only this page's own scripts to run. */
export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const [, first] = pathname.split("/");
  if (!first || !isLang(first)) {
    const wanted = (request.headers.get("accept-language") ?? "").toLowerCase().split(",").map((l) => l.trim().slice(0, 2));
    const lang = wanted.find(isLang) ?? "en";
    return NextResponse.redirect(new URL(pathname === "/" ? `/${lang}` : `/${lang}${pathname}`, request.url));
  }

  const nonce = btoa(crypto.randomUUID());
  const dev = process.env.NODE_ENV === "development";
  const policy = [
    "default-src 'self'",
    // 'wasm-unsafe-eval' lets the page unpack the 3D file; it does not allow text to run as a script.
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic' 'wasm-unsafe-eval'${dev ? " 'unsafe-eval'" : ""}`,
    dev ? "style-src 'self' 'unsafe-inline'" : `style-src 'self' 'nonce-${nonce}'`,
    "img-src 'self' data: blob:", // the 3D model unpacks its own images
    "connect-src 'self' blob:",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join("; ");
  const headers = new Headers(request.headers);
  headers.set("x-nonce", nonce);
  headers.set("Content-Security-Policy", policy);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set("Content-Security-Policy", policy);
  return response;
}

export const config = { matcher: ["/((?!_next/static|_next/image|icon.svg|stills/).*)"] };
