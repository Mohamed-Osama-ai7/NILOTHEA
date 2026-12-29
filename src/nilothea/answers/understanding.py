"""Work out what a question asks and which record it means, before looking at any evidence.

Rules, not a model: the same question always gives the same reading. A word we do not know stops the
answer, because guessing around it is how a true but irrelevant statement gets presented as an answer.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType

import yaml

from nilothea.evidence.claims import PROPERTIES
from nilothea.evidence.models import LANGUAGES, EntityType, Language
from nilothea.retrieval.text import _LOCK, _stemmers, normalize

LEXICON_FILE = Path(__file__).with_name("lexicon.yaml")
_RAW = yaml.safe_load(LEXICON_FILE.read_text(encoding="utf-8"))
_PHRASES = [(re.compile(p), f" {word} ") for p, word in _RAW["phrases"].items()]
_ARABIC_PREFIX = re.compile(r"^(?:وال|بال|كال|فال|لل|ال)(?=\w{3})")


def _bare(word: str, lang: Language) -> set[str]:
    """The word, and in Arabic also without the article and attached prepositions."""
    bases = {word}
    if lang == "ar":
        bases.add(_ARABIC_PREFIX.sub("", word))
        if len(word) > 4 and word[0] in "وبلف":
            bases.add(_ARABIC_PREFIX.sub("", word[1:]))
    return bases


@lru_cache(maxsize=8192)
def _forms(word: str, lang: Language) -> frozenset[str]:
    bases = _bare(word, lang)
    with _LOCK:
        return frozenset(bases | {_stemmers[lang].stemWord(b) for b in bases if len(b) > 3})


_WRITTEN: dict[Language, dict[str, frozenset[str]]] = {
    lang: {group: frozenset(normalize(words).split()) for group, words in _RAW[lang].items()} for lang in LANGUAGES
}
# Short function words and doer nouns match as written only: "discover" must not count as "discoverer".
_AS_WRITTEN = {"who", "when", "where", "what", "which", "why", "how", "much", "yesno", "now", "of", "finder", "maker",
               "ignore", "same"}
_STEMS: dict[Language, dict[str, frozenset[str]]] = {
    lang: {g: frozenset(f for w in ws for f in _forms(w, lang)) for g, ws in groups.items() if g not in _AS_WRITTEN}
    for lang, groups in _WRITTEN.items()
}
_NUMBERS = {
    "rec_je_number": "ent_je46341",
    "rec_cast_statue_number": "ent_cast_1933_statue",
    "rec_cast_base_number": "ent_cast_1933_base",
    "rec_oim_number": "ent_oim_e10589",
    "rec_torso_number": "ent_cairo_4_6_19_1",
    "rec_philip_name": "ent_philip",
    "rec_benha_name": "ent_athribis_benha",
}


# Words that may accompany each question. Any other meaningful word means we would be ignoring part of the
# question, so the answer stops. "Who wrote the texts?" must not be answered with what the texts are for.
_HARMLESS = {"what", "which", "yesno", "of", "ignore", "exist", "tell", "statue", "base", "piece"}
_EXPLAINS: dict[str, set[str]] = {
    prop: set(groups.split())
    for prop, groups in {
        "description": "who job care",
        "nature": "original copy scan same now keep material",
        "purpose": "why purpose protect text sick make how",
        "healing_use": "how why purpose water sick protect make text",
        "shows": "who front child show original",
        "portrays": "who front child show original",
        "cat_spell": "cat story protect text sick water",
        "date_made": "when how much old date period make original",
        "made_before": "before make when old original",
        "ruler": "king rule who when make period date name",
        "made_by": "who make maker name original",
        "commissioned_by": "who why order make copy name original purpose museum",
        "published_by": "who make maker scan publish name when",
        "scanned_by": "who make maker scan publish name",
        "found_by": "who find finder name when where place date how original",
        "found_on": "who find finder name when where place date how original",
        "found_at": "who find finder name when where place date how original buy comefrom",
        "found_how": "how find original",
        "material": "material matname make how original",
        "dimensions": "size big how much original",
        "keeper": "where keep now museum original who same copy place name",
        "acquired": "buy how when where who museum date place original keep",
        "history": "history when where date original",
        "other_statue": "other",
        "link": "same original keep",
        "licence": "licence how purpose copy who",
        "parents": "father family who name how",
        "family": "family child father how much who name",
        "lived": "live when where place old period date how",
        "falcons": "bird care bury how protect",
        "embalming_house": "embalm house size big make how much bird",
        "statues_known": "how much",
        "holdings": "keep museum now copy original where",
        "represents": "show original copy scan",
        "different_from": "same where place other how much",
    }.items()
}


# "The base" alone fits three records. On an object's page it means that object's own base.
_BASES = {
    "ent_je46341": "ent_je46341_socle", "ent_je46341_socle": "ent_je46341_socle",
    "ent_cast_1933": "ent_cast_1933_base", "ent_cast_1933_base": "ent_cast_1933_base",
    "ent_oim_e10589": "ent_oim_e10589",
}


def rules_version() -> str:
    """Changes whenever the words or the rules change, so every answer can be traced to its rules."""
    return hashlib.sha256(LEXICON_FILE.read_bytes() + Path(__file__).read_bytes()).hexdigest()[:12]


@dataclass(frozen=True)
class Reading:
    properties: tuple[str, ...]  # what is asked; empty when not recognised
    subjects: tuple[str, ...]  # records meant; several means the visitor must choose
    named: bool  # the question itself names the record, rather than "it" or "the statue"
    other: str | None = None  # second record in a question about a link
    unknown_words: tuple[str, ...] = ()  # not understood, or understood but not covered by the property
    outside: bool = False  # about something this collection does not describe


@dataclass(frozen=True)
class _Words:
    groups: frozenset[str]
    numbers: tuple[str, ...]
    unknown: tuple[str, ...]

    def has(self, *any_of: str) -> bool:
        return any(g in self.groups for g in any_of)

    def all(self, *all_of: str) -> bool:
        return all(g in self.groups for g in all_of)


def _read_words(question: str, lang: Language, names: Mapping[str, str]) -> _Words:
    text = re.sub(r"(\w)['’]s\b", r"\1", normalize(question))
    ours = sorted(names, key=len, reverse=True)  # the longest name wins
    for n, name in enumerate(ours):
        if not all(word in text for word in name.split()):  # keeps thousands of names cheap
            continue
        spaced = r"\W+".join(map(re.escape, name.split()))
        text = re.sub(rf"(?<!\w)(?:[وبلف]?){spaced}(?!\w)", f" named{n} ", text)
    numbered = _NUMBERS | {f"named{n}": names[name] for n, name in enumerate(ours)}
    for pattern, word in _PHRASES:
        text = pattern.sub(word, text)
    tokens = re.findall(r"\w+", text)
    groups: set[str] = set()
    numbers, unknown = [], []
    for i, token in enumerate(tokens):
        if token in numbered:
            numbers.append(numbered[token])
            continue
        # Arabic "من" means "who" at the start of a question and "from" elsewhere.
        if lang == "ar" and token == "من" and (i > 0 or (len(tokens) > 1 and _is(tokens[1], "ar", "which", "where"))):
            groups.add("of")
            continue
        written, stems = _WRITTEN[lang], _STEMS[lang]
        found = (
            {g for g, words in written.items() if token in words}
            or {g for g, words in written.items() if _bare(token, lang) & words}
            or {g for g, words in stems.items() if _forms(token, lang) & words}
        )
        if found:
            groups |= found
        elif not (token.isdigit() and len(token) < 3):
            unknown.append(token)
    return _Words(frozenset(groups), tuple(numbers), tuple(unknown))


def _is(token: str, lang: Language, *groups: str) -> bool:
    return any(token in _WRITTEN[lang][g] for g in groups)


def _properties(w: _Words, kind: str) -> tuple[str, ...]:
    """What is asked. kind is the sort of record named: object, model, cast, person, place, holder or ''."""
    has, both = w.has, w.all
    asks = has("who", "when", "where", "what", "which", "why", "how", "much")

    if has("wrote") or both("who", "text"):
        return ("text_author",)
    if has("price"):
        return ("price",)
    if has("weight"):
        return ("weight",)
    if has("licence"):
        return ("licence",)
    if kind == "place":
        return ("different_from",)
    if has("father"):
        return ("parents",)
    if has("born"):
        return ("born",)
    if has("die"):
        return ("died",)
    if has("bird"):
        return ("falcon_burial",) if both("where", "bury") else ("falcons",)
    if has("tomb") or both("where", "bury"):
        return ("burial_place",)
    if has("embalm") or (has("house") and has("size", "big", "make")) or (kind == "person" and both("what", "make")):
        return ("embalming_house",)
    if has("bury"):  # "Was Djedhor buried in Cairo?" asks about his grave; "What did he have buried?" does not
        return ("falcons",) if has("what") else ("burial_place",)
    if kind == "person" and has("family"):
        return ("family",)
    if has("cat"):
        return ("cat_spell",)

    if has("same") and not has("who", "size"):
        return ("link",)
    if has("before") and not has("rule", "king"):
        return ("made_before",)
    if both("much", "statue") and not has("size", "big", "old", "find", "water"):
        return ("statues_known",)
    if both("other", "statue") and not has("make", "find", "size", "material"):
        return ("other_statue",)
    if has("original", "copy", "scan") and not asks:
        return ("nature",)
    if has("history"):
        return ("history",)

    found = []
    if has("find", "finder"):
        if has("who", "finder"):
            found.append("found_by")
        if has("when", "date"):
            found.append("found_on")
        if has("where", "place"):
            found.append("found_at")
        if has("how") and not found:
            found.append("found_how")
        return tuple(found) or ("found_at",)
    if has("buy"):
        return ("acquired",) if not (has("where") and kind == "object") else ("found_at", "acquired")

    if has("king"):
        return ("ruler",)
    if has("scan") and has("who"):
        return ("scanned_by",)
    if has("publish"):
        return ("published_by",)
    if has("order") and has("who", "why", "make", "rec_cast"):
        return ("commissioned_by",)
    if has("maker") or both("who", "make"):
        return ("published_by", "scanned_by") if kind == "model" else ("made_by",)
    if has("period") or has("old") or both("when", "make") or (has("when", "date") and not has("water", "text")):
        return ("lived",) if kind == "person" else ("date_made",)
    if has("live"):
        return ("lived",)
    if has("size") or (has("how") and has("big")) or both("much", "big"):
        return ("dimensions",)
    if has("material", "matname"):
        return ("material",)
    if both("what", "make") and not has("water"):
        return ("material",)
    if has("water", "sick") and not has("text"):
        return ("healing_use",)
    if has("front", "child"):
        return ("shows",)
    if has("why") and kind == "cast":
        return ("commissioned_by",)
    if has("why", "purpose", "protect") or (has("text") and not has("where")):
        return ("description",) if kind == "person" else ("purpose",)
    if has("job") or (has("care") and kind == "person"):
        return ("description",)
    if both("which", "museum") or has("where", "keep", "now") or both("who", "same"):
        return ("keeper",)
    if kind == "holder" and has("what", "exist", "piece", "statue", "yesno"):
        return ("holdings",)
    if has("show"):
        return ("represents",) if kind == "model" else ("shows", "portrays")
    if has("who") and kind != "person":
        return ("portrays",)
    if has("what", "who", "tell") or not asks:
        return ("description",)
    return ()


def understand(
    question: str, lang: Language, page_record: str | None = None,
    names: Mapping[str, str] = MappingProxyType({}), onboarded: Mapping[str, Mapping[str, str]] = MappingProxyType({}),
) -> Reading:
    """names and onboarded come from the data, so an object from any museum needs no rule of its own here."""
    w = _read_words(question, lang, {**onboarded.get(page_record, {}), **names})
    if meant := _onboarded(w, page_record, onboarded):
        return meant
    has = w.has
    subjects: list[str] = list(dict.fromkeys(w.numbers))
    kind, named = "", bool(subjects)
    an_object = has("statue", "base", "piece", "museum", "find", "size", "material", "same")
    something = an_object or has("rec_djedhor")

    if not subjects:
        if has("rec_model"):
            subjects, kind = ["ent_model_w302"], "model"
        elif has("rec_torso"):
            subjects = ["ent_cairo_4_6_19_1"]
        elif has("rec_cast") or (has("rec_swansea") and something):
            subjects = ["ent_cast_1933_base"] if has("base") else ["ent_cast_1933"]
        elif has("rec_chicago") and (has("base", "statue") or (has("piece") and not has("exist", "what"))):
            subjects = ["ent_oim_e10589"]
        elif has("rec_chicago"):
            subjects, kind = ["ent_isac"], "holder"
        elif has("rec_swansea"):
            subjects, kind = ["ent_egypt_centre"], "holder"
        elif has("base") and not has("rec_cairo", "original"):
            subjects = [_BASES[page_record]] if page_record in _BASES else sorted(set(_BASES.values()))
        elif has("base"):
            subjects = ["ent_je46341_socle"]
        elif has("statue") or (has("rec_cairo") and (an_object or not has("rec_djedhor")) and something):
            subjects = ["ent_je46341"]
        elif has("rec_djedhor") or has("rec_person"):
            subjects, kind = ["ent_djedhor"], "person"
        elif has("rec_philip"):
            subjects, kind = ["ent_philip"], "person"
        elif has("rec_athribis", "rec_benha", "rec_sohag"):
            subjects, kind = ["ent_athribis_benha"], "place"
        named = bool(subjects) and has(
            "rec_model", "rec_torso", "rec_cast", "rec_chicago", "rec_swansea", "rec_cairo", "rec_djedhor",
            "rec_person", "rec_philip", "rec_athribis", "rec_benha", "rec_sohag", "base",
        )
    if subjects and not kind:
        kind = {
            "ent_model_w302": "model", "ent_cast_1933": "cast", "ent_cast_1933_base": "cast",
            "ent_cast_1933_statue": "cast", "ent_philip": "person", "ent_athribis_benha": "place",
        }.get(subjects[0], "object")
    if "ent_athribis_benha" in w.numbers and has("statue", "find"):
        subjects, kind = ["ent_je46341"], "object"

    asked = _properties(w, kind)
    in_a_place = has("rec_chicago", "rec_swansea", "rec_cairo", "rec_athribis", "rec_benha", "rec_sohag")
    if asked == ("description",) and kind in {"object", "cast"} and in_a_place and not has("what", "who", "tell"):
        asked = ("keeper",)  # "Is the headless statue in Chicago?" asks where it is, not what it is
    if asked == ("description",) and kind == "person" and in_a_place and not has("what", "who", "tell", "job"):
        asked = ("lived",)

    explained = _HARMLESS.union(*(_EXPLAINS.get(p, w.groups) for p in asked))
    ignored = sorted(g for g in w.groups - explained if not g.startswith("rec_"))
    unexplained = w.unknown + tuple(f"({g})" for g in ignored if asked)

    # A question about the man that only his statue's record answers, and the reverse.
    if asked in {("falcons",), ("falcon_burial",), ("parents",), ("embalming_house",), ("family",), ("statues_known",)}:
        subjects, kind = ["ent_djedhor"], "person"
    elif asked in {("cat_spell",)} and kind != "cast":
        subjects, kind = ["ent_je46341"], "object"
    elif asked in {("healing_use",), ("purpose",), ("shows",)} and not subjects:
        subjects, kind = ["ent_je46341"], "object"
    elif asked == ("lived",) and kind == "object":
        asked = ("date_made",)

    other = None
    if asked == ("link",):
        if len(subjects) > 1 and has("rec_chicago"):
            subjects = ["ent_oim_e10589"]
        if subjects == ["ent_oim_e10589"] and has("statue", "rec_cairo") and not has("rec_torso"):
            other = "ent_je46341"

    # "It" or no subject at all: the page's record, else the pilot's main statue.
    if not subjects or (not named and page_record):
        if page_record:
            subjects = [page_record]
        elif asked and asked not in {("description",), ("link",)} and not unexplained:
            subjects = ["ent_je46341"]

    outside = has("hours") or not subjects or (bool(w.unknown) and not named)
    return Reading(asked, tuple(subjects), named, other, unexplained, outside)


def _onboarded(w: _Words, page_record: str | None, onboarded: Mapping) -> Reading | None:
    """A question about an object that has no rules of its own: named in the question, or the page's object."""
    subjects = tuple(dict.fromkeys(w.numbers))
    here = page_record in onboarded and not subjects and not any(g.startswith("rec_") for g in w.groups)
    if not here and not any(s in onboarded for s in subjects):
        return None
    asked = _properties(w, "object")
    explained = _HARMLESS.union(*(_EXPLAINS.get(p, w.groups) for p in asked)) - {"base"}  # its parts are not recorded
    ignored = tuple(f"({g})" for g in sorted(w.groups - explained) if asked)
    return Reading(asked, (page_record,) if here else subjects, not here, None, w.unknown + ignored, w.has("hours"))


def fits(prop: str, record_type: EntityType) -> bool:
    return prop in {"link", "holdings"} or record_type in PROPERTIES[prop].about
