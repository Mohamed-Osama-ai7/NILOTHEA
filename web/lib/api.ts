import "server-only";
import type { Lang } from "./lang";

const API = process.env.NILOTHEA_API ?? "http://127.0.0.1:8010"; // not "localhost": slow to look up on Windows

export type Citation = {
  source_id: string; institution: string; title: string; attribution: string;
  locator: string; stance: string; url: string; languages: string[];
};
export type Claim = {
  claim_id: string; subject: string; property: string; object: string | null; scope: string | null;
  value_raw: string | null; text: string; link: "component" | "replica" | "association" | null;
  status: "SUPPORTED" | "INTERPRETATION" | "UNKNOWN" | "REJECTED" | "SUPERSEDED";
  certainty: "PROBABLE" | "POSSIBLE" | null; review: string; citations: Citation[];
};
export type Ref = { id: string; label: string; type: string; nature: "original" | "cast" | "digital" | null };
export type Disagreement = { property: string; scope: string | null; values: string[]; claim_ids: string[] };
export type RecordPage = {
  record: { id: string; type: string; nature: Ref["nature"]; labels: Record<Lang, string>; identifiers: Record<string, string> };
  claims: Claim[]; disagreements: Disagreement[]; parts: Ref[];
};
export type InTime = { record: Ref; dates: { first: number; last: number; claim: Claim }[] };
export type Missing = { gap: "no_claim" | "one_source" | "not_reviewed" | "disputed"; property: string; claim_ids: string[] };
export type Links = { records: Ref[]; links: Claim[] };
export type Model = {
  model: Ref; depicts: Ref; note: string; claims: Claim[]; may_display: boolean; attribution: string; licence: string;
};
export type Answer = {
  outcome: "answered" | "needs_choice" | "not_established" | "declined";
  language: Lang; message: string; records: Ref[]; assumed_record: boolean; statements: Claim[];
  disagreements: Disagreement[]; choices: Ref[]; related: Claim[]; suggestions: string[];
};

export class ApiError extends Error {
  constructor(readonly status: number) {
    super(`The evidence service answered ${status}`);
  }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(API + path, { ...init, cache: "no-store", signal: AbortSignal.timeout(8000) });
  } catch {
    throw new ApiError(0);
  }
  if (!response.ok) throw new ApiError(response.status);
  return response.json();
}

async function orNull<T>(request: Promise<T>): Promise<T | null> {
  try {
    return await request;
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null;
    throw error;
  }
}

const object = (id: string) => `/v1/objects/${encodeURIComponent(id)}`;

export const getRecord = (id: string, lang: Lang) => orNull(call<RecordPage>(`${object(id)}?lang=${lang}`));
export const getObjects = (lang: Lang) => call<InTime[]>(`/v1/objects?lang=${lang}`);
export const getQuestions = (id: string, lang: Lang) => orNull(call<string[]>(`${object(id)}/questions?lang=${lang}`));
export const getGaps = (id: string) => orNull(call<Missing[]>(`${object(id)}/gaps`));
export const getLinks = (id: string, lang: Lang) => orNull(call<Links>(`${object(id)}/relationships?lang=${lang}`));
export const getStory = (id: string, lang: Lang) => call<{ text: string }[]>(`${object(id)}/story?lang=${lang}`);
export const getModels = (id: string, lang: Lang) => orNull(call<Model[]>(`${object(id)}/models?lang=${lang}`));

/** The visitor's address is passed on so that one busy visitor does not use up everybody's limit. */
export const postQuestion = (question: string, lang: Lang, objectId: string, address: string | null) =>
  call<Answer>("/v1/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...(address ? { "X-Forwarded-For": address } : {}) },
    body: JSON.stringify({ question, answer_language: lang, object_id: objectId }),
  });
