"use client";

export function PrintButton({ text }: { text: string }) {
  return <button type="button" className="main" onClick={() => window.print()}>{text}</button>;
}
