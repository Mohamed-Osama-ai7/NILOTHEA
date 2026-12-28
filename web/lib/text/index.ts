import type { Lang } from "../lang";
import ar from "./ar";
import de from "./de";
import en, { type Text } from "./en";
import es from "./es";
import fr from "./fr";
import it from "./it";

export type { Text };
export const TEXT: Record<Lang, Text> = { en, ar, de, fr, it, es };
