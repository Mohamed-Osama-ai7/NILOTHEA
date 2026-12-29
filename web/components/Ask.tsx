"use client";

import { useActionState, useEffect, useRef, type ReactNode } from "react";
import type { Text } from "@/lib/text";

export type AskState = { question: string; error: string | null; answer: ReactNode };

type Words = Pick<Text, "askTitle" | "askLabel" | "askHint" | "ask" | "asking" | "tryThese" | "suggestions" | "youAsked">;

export function Ask({ action, t }: { action: (state: AskState, form: FormData) => Promise<AskState>; t: Words }) {
  const [state, submit, pending] = useActionState(action, { question: "", error: null, answer: null });
  const result = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (state.answer) result.current?.scrollIntoView({ block: "nearest" });
  }, [state]);

  return (
    <form action={submit} className="ask" aria-labelledby="ask-title">
      <h2 id="ask-title">{t.askTitle}</h2>
      <label htmlFor="question">{t.askLabel}</label>
      <div className="ask-row">
        <input
          id="question" name="question" type="text" dir="auto" maxLength={500} autoComplete="off" enterKeyHint="search"
          defaultValue={state.question} key={state.question} aria-describedby="ask-hint" aria-invalid={state.error ? true : undefined}
        />
        <button type="submit" className="main" disabled={pending}>{t.ask}</button>
      </div>
      <p id="ask-hint" className="small">{t.askHint}</p>
      {t.suggestions.length ? <p className="small try">{t.tryThese}</p> : null}
      <div className="chips">
        {t.suggestions.map((s) => (
          <button key={s} type="submit" name="suggested" value={s} disabled={pending}>{s}</button>
        ))}
      </div>
      <div ref={result} className="answer" aria-live="polite" aria-busy={pending}>
        {pending ? <p className="waiting">{t.asking}</p> : (
          <>
            {state.error ? <p className="problem">{state.error}</p> : null}
            {state.answer ? (
              <>
                <h3><span className="hidden">{t.youAsked}: </span><bdi>{state.question}</bdi></h3>
                {state.answer}
              </>
            ) : null}
          </>
        )}
      </div>
    </form>
  );
}
