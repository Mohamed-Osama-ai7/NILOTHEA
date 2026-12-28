"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { canDraw, download, strong } from "@/lib/load";
import type { Text } from "@/lib/text";
import type { Moves, Place } from "./ModelScene";

const ModelScene = dynamic(() => import("./ModelScene"), { ssr: false });

type Copy = { src: string; bytes: number };
type State = "closed" | "loading" | "opening" | "open" | "failed" | "unsupported";
type Point = Place & { name: string; text: ReactNode };

/** Nothing is downloaded until the visitor asks, because the model is much heavier than the page. */
export function ModelViewer({ full, light: small, size, poster, points, name, placing, t }: {
  full: Copy; light: Copy; size: string; poster: string | null; points: Point[]; name: string; placing: boolean; t: Text["viewer"];
}) {
  const [state, setState] = useState<State>("closed");
  const [percent, setPercent] = useState(0);
  const [data, setData] = useState<ArrayBuffer | null>(null);
  const [light, setLight] = useState(40);
  const [chosen, setChosen] = useState<string | null>(null);
  const [placed, setPlaced] = useState<string | null>(null);
  const moves = useRef<Moves>(null);
  const loading = useRef<AbortController | null>(null);
  useEffect(() => () => loading.current?.abort(), []);

  async function open() {
    if (!canDraw()) return setState("unsupported");
    const stop = new AbortController();
    loading.current = stop;
    setPercent(0);
    setState("loading");
    try {
      const copy = strong() ? full : small;
      setData(await download(copy.src, copy.bytes, stop.signal, setPercent));
      setState("opening");
    } catch {
      if (!stop.signal.aborted) setState("failed");
    }
  }

  function choose(id: string) {
    setChosen(id);
    const point = points.find((p) => p.id === id);
    if (point) moves.current?.face(point.at);
  }

  if (state === "closed" || state === "failed" || state === "unsupported") {
    return (
      <div className="viewer-closed">
        {poster ? <img src={poster} alt="" width={900} height={900} /> : null}
        {state === "unsupported" ? <p role="alert">{t.unsupported}</p> : (
          <>
            {state === "failed" ? <p role="alert" className="problem">{t.failed}</p> : null}
            <button type="button" className="main" onClick={open}>{state === "failed" ? t.again : t.show} <bdi dir="ltr">({size})</bdi></button>
          </>
        )}
      </div>
    );
  }

  const step = Math.PI / 8;
  const buttons: [string, string, () => void][] = [
    ["left", t.left, () => moves.current?.turn(step, 0)],
    ["right", t.right, () => moves.current?.turn(-step, 0)],
    ["up", t.up, () => moves.current?.turn(0, -step / 2)],
    ["down", t.down, () => moves.current?.turn(0, step / 2)],
    ["closer", t.closer, () => moves.current?.closer(0.8)],
    ["further", t.further, () => moves.current?.closer(1.25)],
    ["reset", t.reset, () => { setChosen(null); moves.current?.reset(); }],
  ];
  const shown = points.find((p) => p.id === chosen);
  return (
    <div className="viewer">
      {/* The wheel keeps scrolling the page. Buttons and two fingers bring the model closer. */}
      <div className="viewer-stage" role="img" aria-label={name} onWheelCapture={(e) => { if (!e.ctrlKey) e.stopPropagation(); }}>
        {data ? (
          <ModelScene
            data={data} places={points} chosen={chosen} light={light} moves={moves} onChoose={choose}
            onReady={() => setState("open")} onError={() => { setData(null); setState("failed"); }}
            onPlace={placing ? (at) => setPlaced(JSON.stringify(at)) : undefined}
          />
        ) : null}
        {state !== "open" ? <p className="stage-note" role="status">{t.loading} <bdi>{percent}%</bdi></p> : null}
      </div>
      <div className="chips tools">
        {buttons.map(([id, label, act]) => <button key={id} type="button" onClick={act} disabled={state !== "open"}>{label}</button>)}
      </div>
      <label className="lamp">
        <span>{t.light}</span>
        <input type="range" dir="ltr" min={-88} max={88} value={light} onChange={(e) => setLight(e.target.valueAsNumber)} />
      </label>
      {points.length ? (
        <div className="points">
          <p><strong>{t.points}</strong></p>
          <div className="chips">
            {points.map((p) => <button key={p.id} type="button" aria-pressed={p.id === chosen} onClick={() => choose(p.id)}>{p.name}</button>)}
          </div>
          <div aria-live="polite">{shown ? <><p className="small">{t.original}</p>{shown.text}</> : null}</div>
        </div>
      ) : null}
      {placed ? <p className="small" dir="ltr">at: <code>{placed}</code></p> : null}
    </div>
  );
}
