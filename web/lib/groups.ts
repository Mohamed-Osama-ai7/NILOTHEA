import type { Claim, Disagreement } from "./api";
import type { Text } from "./text";

type Group = keyof Text["groups"];

const PROPERTY_GROUP: Record<string, Group> = {
  date_made: "when", made_before: "when", ruler: "when", commissioned_by: "when", made_by: "when",
  found_at: "where", found_on: "where", found_by: "where", found_how: "where",
  material: "stone", dimensions: "size", keeper: "now", acquired: "now",
  description: "who", lived: "who", family: "who", parents: "who",
  nature: "copies", replica_of: "copies", represents: "copies",
};
const ORDER: Group[] = ["who", "when", "where", "stone", "size", "now", "copies", "more"];

/** One entry is a single statement, or several that disagree with each other. */
export type Entry = { claims: Claim[]; differ: boolean };

/** Keeps every statement, and puts those that disagree side by side. */
export function entries(claims: Claim[], disagreements: Disagreement[]): Entry[] {
  const done = new Set<string>();
  const list: Entry[] = [];
  for (const claim of claims) {
    if (done.has(claim.claim_id)) continue;
    const ids = disagreements.find((d) => d.claim_ids.includes(claim.claim_id))?.claim_ids ?? [];
    const together = claims.filter((c) => ids.includes(c.claim_id));
    const entry = together.length > 1 ? { claims: together, differ: true } : { claims: [claim], differ: false };
    entry.claims.forEach((c) => done.add(c.claim_id));
    list.push(entry);
  }
  return list;
}

export function grouped(claims: Claim[], disagreements: Disagreement[], person: boolean) {
  const groups = new Map<Group, Claim[]>();
  for (const claim of claims) {
    const found = PROPERTY_GROUP[claim.property] ?? "more";
    const name = found === "who" && !person ? "more" : found;
    groups.set(name, [...(groups.get(name) ?? []), claim]);
  }
  return ORDER.filter((name) => groups.has(name)).map((name) => ({ name, entries: entries(groups.get(name)!, disagreements) }));
}
