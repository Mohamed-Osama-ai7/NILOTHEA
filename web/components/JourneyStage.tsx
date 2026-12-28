"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useRef, useState } from "react";
import { canDraw, download, strong } from "@/lib/load";
import type { Text } from "@/lib/text";
import type { Course } from "./JourneyScene";

const JourneyScene = dynamic(() => import("./JourneyScene"), { ssr: false });
type Copy = { src: string; bytes: number };
type Device = Navigator & { connection?: { saveData?: boolean } };

/**
 * The statue behind the words. Without it (no scripts, no 3D, an error, or data saving) every stop shows its
 * own picture, and nothing else changes.
 */
export function JourneyStage({ full, light, side, t }: { full: Copy; light: Copy; side: 1 | -1; t: Text["j"] }) {
  const [data, setData] = useState<ArrayBuffer | null>(null);
  const [state, setState] = useState<"waiting" | "asks" | "loading" | "live" | "off">("waiting");
  const [percent, setPercent] = useState(0);
  const course = useRef<Course>({ at: 0, spin: 0, lamp: 0, still: false });
  const wake = useRef<(() => void) | null>(null);
  const stage = useRef<HTMLDivElement>(null);
  const stop = useRef<AbortController | null>(null);

  const load = useCallback(() => {
    const copy = strong() ? full : light;
    stop.current = new AbortController();
    setState("loading");
    download(copy.src, copy.bytes, stop.current.signal, setPercent).then(setData, () => {
      if (!stop.current?.signal.aborted) setState("off");
    });
  }, [full, light]);

  useEffect(() => {
    // One step later, so that the words and the first picture are drawn before anything heavy starts.
    const later = setTimeout(() => {
      if (!canDraw()) setState("off");
      else if ((navigator as Device).connection?.saveData) setState("asks");
      else load();
    }, 60);
    return () => { clearTimeout(later); stop.current?.abort(); };
  }, [load]);

  useEffect(() => {
    const journey = stage.current?.closest<HTMLElement>(".journey");
    if (!journey) return;
    journey.classList.toggle("live", state === "live");
  }, [state]);

  useEffect(() => {
    const journey = stage.current?.closest<HTMLElement>(".journey");
    const stops = [...(journey?.querySelectorAll<HTMLElement>(".stop") ?? [])];
    const quiet = matchMedia("(prefers-reduced-motion: reduce)");
    let shown = -1;
    const read = () => {
      const middle = window.innerHeight / 2;
      const centres = stops.map((s) => { const r = s.getBoundingClientRect(); return r.top + r.height / 2 - middle; });
      const next = centres.findIndex((c) => c > 0);
      const at = next < 0 ? stops.length - 1 : next === 0 ? 0 : next - centres[next]! / (centres[next]! - centres[next - 1]!);
      course.current.at = at;
      course.current.still = quiet.matches;
      journey?.style.setProperty("--course", String(at / (stops.length - 1)));
      const now = Math.round(at);
      if (now !== shown) {
        shown = now;
        for (const [i, a] of [...(journey?.querySelectorAll(".course a") ?? [])].entries()) a.toggleAttribute("data-now", i === now);
      }
      wake.current?.();
    };
    const scrolled = () => { course.current.spin = 0; read(); };
    const lamp = (e: Event) => { course.current.lamp = (e as CustomEvent<number>).detail; wake.current?.(); };
    read();
    addEventListener("scroll", scrolled, { passive: true });
    addEventListener("resize", read);
    addEventListener("lamp", lamp);
    return () => { removeEventListener("scroll", scrolled); removeEventListener("resize", read); removeEventListener("lamp", lamp); };
  }, []);

  const drag = useRef<number | null>(null);
  return (
    <div className="stage" ref={stage}>
      <div
        className="scene" aria-hidden="true"
        onPointerDown={(e) => { drag.current = e.clientX; e.currentTarget.setPointerCapture(e.pointerId); }}
        onPointerMove={(e) => {
          if (drag.current === null) return;
          course.current.spin -= (e.clientX - drag.current) * 0.008;
          drag.current = e.clientX;
          wake.current?.();
        }}
        onPointerUp={() => { drag.current = null; }} onPointerCancel={() => { drag.current = null; }}
      >
        {data && state !== "off" ? (
          <JourneyScene data={data} course={course} wake={wake} side={side} onReady={() => setState("live")} onError={() => { setData(null); setState("off"); }} />
        ) : null}
      </div>
      {state === "asks" ? <button type="button" className="main" onClick={load}>{t.load}</button> : null}
      {state === "loading" ? <p className="arriving" role="status">{t.loading} <bdi>{percent}%</bdi></p> : null}
      {state === "live" ? <p className="arriving hint">{t.drag}</p> : null}
    </div>
  );
}

/** Low light across the surface is how carved signs are read, so the visitor holds the lamp. */
export function Lamp({ label }: { label: string }) {
  return (
    <label className="lamp only-live">
      <span>{label}</span>
      <input type="range" dir="ltr" min={-100} max={100} defaultValue={0} onChange={(e) => dispatchEvent(new CustomEvent("lamp", { detail: e.target.valueAsNumber }))} />
    </label>
  );
}
