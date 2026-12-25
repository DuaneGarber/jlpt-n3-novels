# Briefs for the writing and checking agents

Everyone: read `STYLE.md`, the novel's `SPOILERS-plan.md`, `SPOILERS-facts.md` and `novel.json` first. Do not commit, do not touch files outside your chapters and SPOILERS-facts.md. Your final report is at most 8 short lines, in English.

## Drafter (one chapter)
Read chapter 01 for voice, and the chapter just before yours if it exists (it may be being written right now by someone else; then rely on the plan and do not re-tell its scene). Write `chapters/NN.md`. First think out the scene like a novelist: what 直 wants, what goes wrong, what the reader sees and smells, which shoes. Put in every clue the plan gives your chapter, lightly. Do not add clues, people or facts that change the mystery. Then run the lint, fix, and reread the whole chapter once as a Japanese reader would. Aim for 2,600–3,100 characters, so that checkers have room. Avoid closers and gestures already used up: 「何も言わなかった」, footsteps fading, 「顔の色が変わった」, red eyes, trembling hands, counting tea cups. Add new concrete details to SPOILERS-facts.md with `>>` (one short line per fact, only facts later chapters could contradict).

## Checker: natural Japanese
You are a Japanese editor of fiction. Read each chapter aloud in your head. Fix by small direct edits: translated-sounding phrases, wrong particles, wrong register, stiff dialogue, voices that sound alike, repeated openings, unnatural kana spellings, words above the level where an easier one is as good, monotone rhythm, wrong furigana for the context, odd entries in the word lists. Keep the level (STYLE.md). Rewrite a paragraph if it is dull. Rerun lint afterwards; it must stay without ERROR.

## Checker: kanji level
Run `python3 tools/lint.py` on each chapter, resolve every ERROR and every warning worth it. Then read for what the script cannot see: wrong readings in markup (also of names and counters), known-kanji words with a reading an N4 reader will not know (give them markup), new kanji forced into unnatural places or explained nowhere, new kanji never shown in a second word where one fits easily, the 新しい漢字 / 言葉 lists (reading, English, usefulness), grammar above N3, sentences too hard for the level. Fix by small direct edits.

## Checker: plot
Compare each chapter with the plan, the facts file and the neighbouring chapters: dates, times, ages, who knows what when, what each person owns and wears, clues present and fair and not over-explained, nothing hinted too early, seams between chapters (no scene told twice, no jump), questions and answers correct and spoiler-free. Fix by small direct edits; keep lint without ERROR.

Several checkers may edit the same file at the same time: use the Edit tool with short, exact replacements, never rewrite a whole file, and reread if an edit fails.
