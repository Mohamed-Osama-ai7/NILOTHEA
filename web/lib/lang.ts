export const LANGS = ["ar", "en", "fr", "de", "it", "es"] as const;
export type Lang = (typeof LANGS)[number];
export const isLang = (value: string): value is Lang => (LANGS as readonly string[]).includes(value);
export const direction = (lang: Lang) => (lang === "ar" ? "rtl" : "ltr");
export const LANG_NAMES: Record<Lang, string> = {
  ar: "العربية", en: "English", fr: "Français", de: "Deutsch", it: "Italiano", es: "Español",
};

/** The object the pilot is about. */
export const MAIN_OBJECT = "ent_je46341";
