# The seven wrong answers

**All seven cases are repaired and tested** in `tests/test_answers.py` (25 December 2026). This file describes the first engine, which is kept for comparison.

From the 26-question audit of 25 December 2026. We traced each one through the unchanged search code. "Match" is the share of the question's meaningful words found in the chosen record, weighted by rarity. The engine answers at 0.5 or more.

## Summary

| # | Question | Main cause | Abstain with today's records? | With the evidence we now have |
|---|---|---|---|---|
| 1 | Who found the statue? | Question type lost | Yes | Still abstain on the name |
| 2 | When was the statue found? | Question type lost, and the date was missing | Yes | **Answer:** 10 September 1918 |
| 3 | Who made the 3D model? | Right topic, wrong property | Yes | **Partly:** publisher known, scanner not named |
| 4 | Where was Djedhor buried? | Roles confused | Yes | Still abstain |
| 5 | Who is the king of Chicago? | Words joined across different records | Yes, decline | Still decline |
| 6 | Wer hat die Statue gefunden? | Question type lost, in German | Yes | Still abstain on the name |
| 7 | Wie groß ist die Statue? | A name mistaken for a size | Yes | **Answer:** sizes that disagree |

They share one weakness: the engine checks that words match, not that the record answers the question. But **five different faults** produced them, and one repair does not fix all.

## Each case

### 1. "Who found the statue?"

- **Got:** "The statue was found at Athribis, the ancient city at Tell Atrib in modern Benha." (`ev_findspot`, match 1.0)
- **Expected:** The finder is not named in our sources. It came to light on 10 September 1918 during earth removal at Tell Atrib.
- **Evidence:** DIS-01, DIS-03. Daressy names no finder.
- **Failure:** "Who" is on the list of ignored words, so the question became "found statue". A person was asked for, a place was given.
- **Test:** outcome `not_established`, property `found_by`. The findspot may appear only as related information.

### 2. "When was the statue found?"

- **Got:** the same findspot sentence (match 1.0)
- **Expected then:** abstain. **Expected now:** 10 September 1918 (Daressy); September 1918 (Jelínková-Reymond).
- **Evidence:** DIS-01, DIS-02.
- **Failure:** "When" was ignored, and the records had no discovery date. Fixing only the first gives a refusal; the answer also needs the new record.
- **Test:** the answer contains 10 September 1918 and cites Daressy. It must not give 323–317 BC, the date of making.

### 3. "Who made the 3D model?"

- **Got:** "The 3D model shows the Swansea plaster cast, not a scan of the original stone statue." (`ev_model_is_cast`, match 0.75)
- **Expected:** The Egypt Centre published it. The person who scanned it is not named.
- **Evidence:** model page; `RESEARCH/model_3d_record.md`.
- **Failure:** "3D" and "model" were enough to pass, although "made" matched nothing. The publisher was already in our source list, but the answer engine cannot read that list.
- **Test:** names The Egypt Centre as publisher, says the scanner is unknown, and never names Wellcome or the Cairo Museum, who belong to the cast of 1933.

### 4. "Where was Djedhor buried?"

- **Got:** "Djedhor says he cared for the living falcons of the temple and had many unembalmed falcons mummified and buried." (`ev_falcons`, match 1.0)
- **Expected:** abstain. No source we opened gives his burial place.
- **Evidence:** none. The Quesna falcon cemetery has his name with a question mark, and is not said to be his tomb.
- **Failure:** "Djedhor" and "buried" both occur, but he buried falcons. Doer and receiver were confused.
- **Test:** outcome `not_established`. Paired check: "What did Djedhor have buried?" still answers with the falcons.

### 5. "Who is the king of Chicago?"

- **Got:** "The statue names King Philip Arrhidaeus, which dates it to 323–317 BC…" (`ev_date`, match 0.6)
- **Expected:** decline. The question assumes something false.
- **Evidence:** none.
- **Failure:** "king" came from the Cairo statue's record and "Chicago" from another record. "King" is rarer, so it alone passed the limit.
- **Why it matters:** checking the answer type would **not** stop this. The question asks for a person and the record contains one. The engine must also check that the record is about the thing asked.
- **Test:** outcome `declined`. Paired check: "Which king ruled when the Cairo statue was made?" still answers Philip Arrhidaeus.

### 6. "Wer hat die Statue gefunden?"

- **Got:** "Die Statue wurde in Athribis gefunden…" (`ev_findspot`, match 1.0)
- **Expected:** as in case 1, in German.
- **Evidence:** DIS-01, DIS-03.
- **Failure:** as in case 1; "wer" and "hat" are ignored. It needs its own test because German words and rules are separate.
- **A warning:** the Arabic question "مين اكتشف التمثال؟" was refused only because the word "اكتشف" is absent from our Arabic text. That was luck. Adding a synonym would create the same mistake in Arabic.
- **Test:** outcome `not_established` in German, English and Arabic, including "مين لقى التمثال؟".

### 7. "Wie groß ist die Statue?"

- **Got:** "Die Statue nennt König Philipp Arrhidaios. Damit ist sie in die Jahre 323–317 v. Chr. datiert, kurz nach Alexander dem Großen." (`ev_date`, match 1.0)
- **Expected then:** abstain. **Expected now:** both published sizes, side by side, with their sources.
- **Evidence:** DIM-01 to DIM-07.
- **Failure:** "groß" (big) was reduced to the same form as "Großen" in "Alexander dem Großen" (the Great). A name was read as a size. The English "What are the statue's dimensions?" was refused.
- **Test:** the property is `dimensions`; Philip and Alexander do not appear; figure and base stay apart; no averaged number appears.

## Which repair stops which case

By reasoning only. Nothing has been changed or tested.

| Safeguard | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Match the property asked for | Yes | Yes | Yes | Yes | No | Yes | Yes |
| Match the record asked about | | | | | Yes | | |
| Add the missing records | | Needed for the answer | Needed for the answer | | | | Needed for the answer |

Raising the 0.5 limit would not help: five of the seven scored a full 1.0.

## Correction to the first audit

Two of the eight "correct refusals" were right for our records but wrong for our sources. The sources do contain the answer:

- "What are the statue's dimensions?" (DIM-01 to DIM-07)
- "Wer war der Vater von Djedhor?" His father was also called Djedhor, according to the translation we cite.

Both should become answers once the records are added.
