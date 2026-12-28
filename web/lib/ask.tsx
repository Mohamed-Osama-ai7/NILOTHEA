"use server";

import { headers } from "next/headers";
import { AnswerView } from "@/components/Answer";
import type { AskState } from "@/components/Ask";
import { ApiError, postQuestion } from "./api";
import { isLang } from "./lang";
import { TEXT } from "./text";

const field = (form: FormData, name: string) => {
  const value = form.get(name);
  return typeof value === "string" ? value.trim() : "";
};

/** The question travels in the body of the request, never in an address, and is not written down. */
export async function ask(langValue: string, objectId: string, _: AskState, form: FormData): Promise<AskState> {
  const lang = isLang(langValue) ? langValue : "en";
  const t = TEXT[lang];
  const about = field(form, "about");
  const question = (about && field(form, "asked")) || field(form, "suggested") || field(form, "question");
  if (!question) return { question: "", error: t.emptyQuestion, answer: null };
  if (question.length > 500) return { question: "", error: t.longQuestion, answer: null };
  try {
    const address = (await headers()).get("x-forwarded-for")?.split(",")[0]?.trim() ?? null;
    const answer = await postQuestion(question, lang, about || objectId, address);
    return { question, error: null, answer: <AnswerView answer={answer} question={question} chosen={Boolean(about)} t={t} /> };
  } catch (error) {
    const busy = error instanceof ApiError && error.status === 429;
    return { question, error: busy ? t.tooMany : t.askFailed, answer: null };
  }
}
