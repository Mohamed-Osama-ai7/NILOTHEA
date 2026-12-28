"""An optional language model that joins several sentences into one short text. Off unless the owner switches it on.

    NILOTHEA_LLM=anthropic          switches it on; the key is read by the provider's own package
    NILOTHEA_LLM_MODEL=...          another model of the same provider

It never answers questions. It opens a record's page with a few of our sentences read as one text; the sentences
themselves stay on the page with their sources. The model gets those sentences only, nothing a visitor wrote, and
`problems` compares every word it returns with them. One problem, an error or a slow reply means no text at all.
Sources that differ, and anything not fully supported, are never handed to it: joining such sentences is where a
doubt would get lost.

EXPERIMENTAL: tested with stand-in replies. It has not been run with a real model yet.
"""

import json
import logging
import os
import re
import unicodedata
from collections.abc import Callable
from functools import lru_cache

from pydantic import ValidationError

from nilothea.evidence.claims import Claim, Status
from nilothea.evidence.models import TRANSLATED, Language, Strict
from nilothea.ingestion.collection import disagreements
from nilothea.retrieval.text import normalize, terms

log = logging.getLogger(__name__)
Writer = Callable[[str, str], str]  # instructions and sentences in, JSON out. Any provider fits behind this.

LONGEST = 900  # characters
SECONDS = 6.0  # the page gives up after 8
MOST = 6  # sentences
MODEL = "claude-opus-5-6"
LANGUAGE = {"ar": "Arabic", "en": "English", "de": "German", "fr": "French", "it": "Italian", "es": "Spanish"}
RULES = """You join museum sentences into one short, plain text for a visitor.
Use only the sentences given. Keep their words; add only small joining words such as "and", "also" or "it".
Add no fact, name, number, date, reason, comparison or praise, and leave none of the sentences out.
Write in the language named. For every sentence you write, list the ids of the sentences it is based on."""
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["sentences"],
    "properties": {"sentences": {"type": "array", "items": {
        "type": "object", "additionalProperties": False, "required": ["text", "claim_ids"],
        "properties": {"text": {"type": "string"}, "claim_ids": {"type": "array", "items": {"type": "string"}}},
    }}},
}

# Words that join sentences and state nothing. Everything else must stand in the sentences cited.
JOINING: dict[Language, frozenset[str]] = {k: frozenset(v.split()) for k, v in {
    "en": "a an the and also he she it his her its they their this that these those who which is was are were in of on at to for with as by from",
    "de": "ein eine einen einem einer eines der die das den dem des und auch er sie es sein seine seinen seiner ihr ihre dies diese dieser dieses ist war sind waren in im an am auf zu zum zur für mit als von vom aus",
    "ar": "و في من الي علي ان انه انها هو هي هذا هذه ذلك تلك الذي التي ايضا كما كان كانت به بها له لها عن مع",
    "fr": "un une le la les l et aussi il elle ils elles son sa ses leur ce cet cette ces c qui que qu est etait sont etaient dans en de du des d sur a au aux pour avec comme par s",
    "it": "un uno una il lo la i gli le l e ed anche egli lui lei esso suo sua suoi sue questo questa questi queste che e era sono erano in nel nella di del della dei delle d su a al alla per con come da dal dalla si",
    "es": "un una el la los las lo y e tambien el ella ellos su sus este esta estos estas esto que es era son eran fue en de del sobre a al para con como por se",
}.items()}
NOT = re.compile(
    r"\b(not|no|never|none|nor|without|n't|nicht|kein\w*|nie|niemals|ohne|لا|لم|لن|ليس|ليست|بدون|غير|"
    r"ne|n|pas|jamais|aucun\w*|sans|non|mai|nessun\w*|senza|nunca|ningun\w*|sin|jamas)\b"
)


class StorySentence(Strict):
    text: str
    claim_ids: tuple[str, ...]


class Story(Strict):
    sentences: tuple[StorySentence, ...]


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFD", normalize(text))
    return "".join(c for c in text if not unicodedata.combining(c))


def _words(text: str, lang: Language) -> set[str]:
    found = {w for w in re.findall(r"\w+", _plain(text)) if w not in JOINING[lang]}
    return found if lang in TRANSLATED else {t for w in found for t in terms(w, lang)}


def joinable(claims: list[Claim]) -> list[Claim]:
    """The first supported sentences on which no source differs. One alone needs no joining."""
    disputed = {i for d in disagreements(claims) for i in d["claim_ids"]}
    found = [c for c in claims if c.status is Status.SUPPORTED and c.id not in disputed][:MOST]
    return found if len(found) > 1 else []


def problems(story: Story, claims: list[Claim], lang: Language) -> list[str]:
    """Compares the text with the sentences it cites. It cannot see that right words were put in a wrong order."""
    ours = {c.id: c.text[lang] for c in claims}
    found = []
    used = {i for s in story.sentences for i in s.claim_ids}
    if used != set(ours):
        found.append(f"cites {sorted(used)} instead of {sorted(ours)}")
    if sum(len(s.text) for s in story.sentences) > LONGEST:
        found.append("too long")
    for s in story.sentences:
        base = " ".join(ours.get(i, "") for i in s.claim_ids)
        if new := _words(s.text, lang) - _words(base, lang):
            found.append(f"words that are not in the sources: {sorted(new)}")
        if sorted(NOT.findall(_plain(s.text))) != sorted(NOT.findall(_plain(base))):
            found.append("a 'not' was added or lost")
    said = " ".join(s.text for s in story.sentences)
    if lost := set(re.findall(r"\d+", " ".join(ours.values()))) - set(re.findall(r"\d+", said)):
        found.append(f"numbers left out: {sorted(lost)}")
    return found


class Narrator:
    def __init__(self, write: Writer):
        self._write = write
        self._kept: dict[tuple, Story | None] = {}

    def tell(self, claims: list[Claim], lang: Language) -> Story | None:
        """The same sentences give the same text, so each is written, and paid for, once per record and language."""
        key = (lang, *((c.id, c.text[lang]) for c in claims))
        if key not in self._kept:
            try:
                self._kept[key] = self._tell(claims, lang)
            except Exception as error:  # noqa: BLE001 - the page is complete without this text; nothing here may break it
                log.warning("no joined text: %s", type(error).__name__)
                return None
        return self._kept[key]

    def _tell(self, claims: list[Claim], lang: Language) -> Story | None:
        given = {"language": LANGUAGE[lang], "sentences": [{"id": c.id, "text": c.text[lang]} for c in claims]}
        try:
            story = Story.model_validate_json(self._write(RULES, json.dumps(given, ensure_ascii=False)))
        except ValidationError:
            log.warning("joined text refused: not in the agreed form")
            return None
        if found := problems(story, claims, lang):
            log.warning("joined text refused: %s", "; ".join(found))
            return None
        return story


def _anthropic() -> Writer:
    import anthropic  # an optional package: uv sync --extra llm

    client = anthropic.Anthropic(timeout=SECONDS, max_retries=0)
    model = os.environ.get("NILOTHEA_LLM_MODEL", MODEL)

    def write(rules: str, given: str) -> str:
        reply = client.beta.messages.create(
            model=model, max_tokens=4000, system=rules, messages=[{"role": "user", "content": given}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        )
        if reply.stop_reason != "end_turn":
            raise RuntimeError(f"the model stopped with {reply.stop_reason}")
        return "".join(b.text for b in reply.content if b.type == "text")

    return write


PROVIDERS: dict[str, Callable[[], Writer]] = {"anthropic": _anthropic}


@lru_cache
def narrator() -> Narrator | None:
    name = os.environ.get("NILOTHEA_LLM", "").strip().lower()
    if name in {"", "off", "0", "false"}:
        return None
    if name not in PROVIDERS:
        raise RuntimeError(f"NILOTHEA_LLM={name} is not one of {sorted(PROVIDERS)}")
    return Narrator(PROVIDERS[name]())
