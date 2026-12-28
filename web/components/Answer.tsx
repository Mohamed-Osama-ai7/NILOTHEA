import type { Answer } from "@/lib/api";
import { entries } from "@/lib/groups";
import type { Text } from "@/lib/text";
import { Entries } from "./Statement";

export function AnswerView({ answer, question, chosen, t }: { answer: Answer; question: string; chosen: boolean; t: Text }) {
  return (
    <div className={`outcome ${answer.outcome}`}>
      {answer.message ? <p className="message">{answer.message}</p> : null}
      <Entries list={entries(answer.statements, answer.disagreements)} t={t} />
      {answer.choices.length ? (
        <div className="chips">
          <input type="hidden" name="asked" value={question} />
          {answer.choices.map((c) => <button key={c.id} type="submit" name="about" value={c.id}>{c.label}</button>)}
        </div>
      ) : null}
      {answer.suggestions.length ? (
        <>
          <h4>{t.didYouMean}</h4>
          <div className="chips">
            {answer.suggestions.map((s) => <button key={s} type="submit" name="suggested" value={s}>{s}</button>)}
          </div>
        </>
      ) : null}
      {answer.related.length ? (
        <>
          <h4>{t.alsoKnown}</h4>
          <Entries list={entries(answer.related, answer.disagreements)} t={t} />
        </>
      ) : null}
      {(answer.assumed_record || chosen) && answer.records.length ? (
        <p className="small">{t.takenAs} {answer.records.map((r) => r.label).join(", ")}</p>
      ) : null}
    </div>
  );
}
