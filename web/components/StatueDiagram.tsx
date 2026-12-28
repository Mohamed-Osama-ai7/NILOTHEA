import type { Claim } from "@/lib/api";
import type { Text } from "@/lib/text";
import { Statement } from "./Statement";

/** Every part of the drawing rests on a statement. A part whose statement is withheld is not offered. */
const PARTS = [
  { id: "water", claims: ["clm_je_use"] },
  { id: "figure", claims: ["clm_je_description"] },
  { id: "texts", claims: ["clm_je_purpose", "clm_je_cat"] },
  { id: "stela", claims: ["clm_je_stela"] },
  { id: "base", claims: ["clm_je_socle_part"] },
] as const;

export const DIAGRAM_CLAIMS: ReadonlySet<string> = new Set(PARTS.flatMap((p) => p.claims));

/** Works without scripts: the parts are ordinary radio buttons, and the drawing follows the chosen one. */
export function StatueDiagram({ claims, t }: { claims: Claim[]; t: Text }) {
  const parts = PARTS.map((p) => ({ id: p.id, claims: claims.filter((c) => (p.claims as readonly string[]).includes(c.claim_id)) }))
    .filter((p) => p.claims.length);
  if (!parts.length) return null;
  return (
    <section className="statue" aria-labelledby="statue-title">
      <h2 id="statue-title">{t.diagramTitle}</h2>
      <fieldset>
        <legend className="hidden">{t.diagramTitle}</legend>
        <div className="drawing">
          <Drawing />
          {parts.map((p, i) => (
            <label key={p.id} className={`spot spot-${p.id}`}>
              <input type="radio" name="part" value={p.id} defaultChecked={i === 0} />
              <span>{t.parts[p.id]}</span>
            </label>
          ))}
        </div>
        <div className="part-texts" aria-live="polite">
          {parts.map((p) => (
            <div key={p.id} className={`part part-${p.id}`}>
              <h3>{t.parts[p.id]}</h3>
              {p.claims.map((c) => <Statement key={c.claim_id} claim={c} t={t} />)}
            </div>
          ))}
        </div>
      </fieldset>
      <p className="small">{t.diagramNote}</p>
    </section>
  );
}

function Drawing() {
  return (
    <svg viewBox="0 0 400 440" aria-hidden="true" focusable="false">
      <defs>
        <pattern id="signs" width="26" height="15" patternUnits="userSpaceOnUse">
          <path d="M0 14.5H26" className="rule" />
          <path d="M3 4v6M7 9h5M9.5 4.5v2M15 5h4v5M22 4l2 6" className="sign" />
        </pattern>
      </defs>
      <g className="p-base">
        <path d="M34 330 92 236H308L366 330Z" className="top" />
        <path d="M34 330H366V416H34Z" className="face" />
        <path d="M34 330H366V416H34Z" className="p-texts signs" />
      </g>
      <g className="p-water">
        <path d="M100 274 116 246H284L300 274Q302 280 296 280H104Q98 280 100 274Z" className="basin" />
        <path d="M193 278H207V298H193Z" className="basin" />
        <path d="M134 296H266L278 316Q280 321 274 321H126Q120 321 122 316Z" className="basin" />
      </g>
      <g className="p-figure">
        <path d="M118 268V150Q118 118 150 112H250Q282 118 282 150V268Z" className="face" />
        <path d="M118 150Q118 118 150 112H250Q282 118 282 150Q200 172 118 150Z" className="top" />
        <path d="M136 122Q150 92 156 66Q166 26 200 26Q234 26 244 66Q250 92 264 122Q200 140 136 122Z" className="wig" />
        <path d="M168 70Q160 68 160 78Q161 90 170 90ZM232 70Q240 68 240 78Q239 90 230 90Z" className="skin" />
        <path d="M168 56Q200 46 232 56Q234 90 222 104Q212 114 200 114Q188 114 178 104Q166 90 168 56Z" className="skin" />
        <path d="M192 113H208L210 128H190Z" className="skin" />
        <path d="M178 71Q186 65 194 71M206 71Q214 65 222 71M200 74V86M191 97Q200 101 209 97" className="features" />
        <path d="M124 140Q170 158 236 138M276 140Q230 160 166 140" className="line" />
        <path d="M118 156Q200 178 282 156V268H118Z" className="p-texts signs" />
      </g>
      <g className="p-stela">
        <path d="M168 270V196Q168 172 200 172Q232 172 232 196V270Z" className="slab" />
        <circle cx="200" cy="202" r="7" className="line" />
        <path d="M200 209V238M200 216 184 226M200 216 216 226M194 252 200 238 206 252M180 256H220M182 262H218" className="line" />
      </g>
      <g className="p-pour">
        <path d="M200 0V34M178 36Q150 60 152 112T124 166V262M222 36Q250 60 248 112T276 166V262M200 278V300" />
      </g>
    </svg>
  );
}

export const DIAGRAM_PART: ReadonlyMap<string, (typeof PARTS)[number]["id"]> =
  new Map(PARTS.flatMap((p) => p.claims.map((c) => [c, p.id] as const)));
