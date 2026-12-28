import type { Claim } from "@/lib/api";
import type { Entry } from "@/lib/groups";
import type { Text } from "@/lib/text";

export function Statement({ claim, t }: { claim: Claim; t: Text }) {
  const label =
    claim.status === "SUPPORTED" ? null
    : claim.status === "INTERPRETATION" ? t.status[claim.certainty ?? "OPEN"]
    : t.status[claim.status];
  const [first] = claim.citations;
  return (
    <div className="statement">
      <p>
        {label ? <span className={`mark ${claim.status.toLowerCase()}`}>{label}</span> : null}
        {claim.text}
      </p>
      {first ? (
        <details className="evidence">
          <summary>
            <span className="evidence-word">{claim.citations.length > 1 ? `${t.sources} (${claim.citations.length})` : t.source}</span>{" "}
            <bdi>{first.institution}</bdi>
          </summary>
          <ul>
            {claim.citations.map((c) => (
              <li key={c.source_id + c.locator}>
                <a href={c.url} target="_blank" rel="noreferrer noopener"><bdi>{c.title}</bdi></a>
                {c.stance !== "supports" ? <span className="mark rejected">{c.stance === "contradicts" ? t.contradicts : c.stance}</span> : null}
                <span>{t.place}: <bdi>{c.locator}</bdi></span>
                <span>{t.credit}: <bdi>{c.attribution}</bdi></span>
              </li>
            ))}
          </ul>
        </details>
      ) : null}
    </div>
  );
}

export function Entries({ list, t }: { list: Entry[]; t: Text }) {
  return list.map((entry) =>
    entry.differ ? (
      <div className="differ" key={entry.claims[0]!.claim_id}>
        <p className="differ-note">{t.differ}</p>
        <div className="readings">
          {entry.claims.map((c) => <Statement key={c.claim_id} claim={c} t={t} />)}
        </div>
      </div>
    ) : (
      <Statement key={entry.claims[0]!.claim_id} claim={entry.claims[0]!} t={t} />
    ),
  );
}
