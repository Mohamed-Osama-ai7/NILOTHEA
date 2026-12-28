import { getStory } from "@/lib/api";
import type { Lang } from "@/lib/lang";
import type { Text } from "@/lib/text";

/** A few of the sentences below, joined by a language model. Nothing is shown while the model is switched off. */
export async function Story({ id, lang, t }: { id: string; lang: Lang; t: Text }) {
  const sentences = await getStory(id, lang).catch(() => []); // the page is complete without it
  if (!sentences.length) return null;
  return (
    <section className="story" aria-label={t.story}>
      <p>{sentences.map((s) => s.text).join(" ")}</p>
      <p className="small">{t.storyNote}</p>
    </section>
  );
}
