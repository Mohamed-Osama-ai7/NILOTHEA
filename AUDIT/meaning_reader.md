# Can a model read the questions? Measured 28 December 2026

**Result:** not alone. It suggests; the rules and the visitor decide.

**Model:** multilingual-e5-small, int8, MIT licence, checksums compared with Hugging Face. It runs on the computer, and no question leaves it.

**All questions below were written by the author of the system. None of these figures is an independent test.**

## As the one who answers

At its strictest useful setting, on the 235 development questions:

| | Right | Wrong |
|---|---|---|
| Rules | 147 | 0 (the rules were repaired on these same questions) |
| Model alone | 49 | 26 |

So it was not given the answers.

## As the one who suggests

Set on Arabic, English and German only: suggest from a similarity of 0.84, and only when our question beats the nearest one we must not answer by 0.004.

- The right question was among the first three for 104 of 157 answerable questions.
- For 78 questions without an answer, it stayed silent on 35. For the other 43 it offered something the visitor did not ask. These are offers, not answers.
- It offered something useful for about 7 of the 10 questions the rules miss.

## French, Italian and Spanish

36 questions, first run: **28 as expected.** The misses showed that visitors ask about material, size and museum in more ways than one, so other ways of asking were added for these three. The same questions then gave 31. The second figure is no test: we had seen the questions.

Still wrong: "Elle date de quelle époque ?", "¿Qué faraón gobernaba entonces?" and "¿Para qué son las inscripciones?" get no suggestion. "Cleopatra ha visto la statua?" and "¿Hay wifi?" get suggestions that do not fit.

Repeat with `python -m nilothea.evaluation`.
