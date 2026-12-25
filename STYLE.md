# How chapters are written

The reader knows all N5 and N4 kanji and part of N3 (`reader/known-kanji.json`). Each novel's `novel.json` says which kanji each chapter teaches.

## Kanji and furigana
- Write furigana as `{漢字|かんじ}`; okurigana stays outside: `{返|かえ}す`, `{寒|さむ}い`.
- **Mark every single occurrence** of a taught kanji, an off-list kanji, or a name. The build shows furigana only the first three times per chapter for taught words and names, and always for off-list kanji.
- A kanji taught in a later chapter must not appear yet. Write the word in kana or choose another word.
- Off-list kanji: only when kana would be hard to read; at most 12 different ones per chapter. Otherwise kana.
- Words made only of known kanji get no markup, unless the reading is unusual.
- Each new kanji appears at least 3 times in the body, in natural places, in 2 different words if possible.
- Reuse earlier kanji (lint tells you which are due).

## Japanese
- It is a novel, not a textbook. Real scenes, real talk, small physical details, some humour. Natural first; never force in a word. If a due kanji does not fit, leave it out (lint allows a quarter missing).
- Mostly N4 grammar. Sentences short, usually under 40 characters. Vary the rhythm; avoid strings of 〜た。〜た。 and avoid starting sentence after sentence with わたしは.
- N3 grammar comes in gradually:
  - ch 1–4: about 3 per chapter, from 〜ばかり, 〜まま, 〜ずに, 〜たびに, 〜にとって, 〜くらい, 〜っけ, 〜ように言う, 〜ことになっている
  - ch 5–9: about 5, adding 〜かわりに, 〜せいで, 〜おかげで, 〜として, 〜気がする, 〜ばよかった, 〜てみると, 〜について, 〜っぽい, 〜わけだ, 〜はずがない, 〜ところだった, 〜うちに, 〜とおりに
  - ch 10–16: about 7, adding 〜にちがいない, 〜わけではない, 〜わけにはいかない, 〜最中に, 〜ぶりに, 〜ようとする, 〜っぱなし, 〜べきだ, 〜て以来, 〜しかない, 〜たとたん, 〜によって, 〜としたら, 〜ことはない
  - ch 17–24: freely, adding 〜ば〜ほど, 〜さえ, 〜こそ, 〜につれて, 〜としても, 〜のではないだろうか, 〜くせに, 〜からには, 〜ものだ
- No N2+ grammar. No literary set phrases that need a dictionary.
- Dialogue in 「」, one speaker per line. Each person sounds different.
- Numbers in kanji (二十一日, 十時半) in the story. No ASCII in the story, except a digit that somebody has written and that matters.
- Body length 2,300–3,200 characters (markup not counted).
- End each chapter on a small pull forward, not a summary.

## File format (`chapters/NN.md`)
```
# だれもはかない{靴|くつ}
Body. One paragraph per line, blank line between. `***` alone for a scene break.

## 新しい漢字
靴|くつ|shoes|長靴|ながぐつ
(漢字|reading used in this chapter|English|example word|its reading; exactly the chapter's kanji, in order)

## 言葉
宿|やど|inn
(8–12 useful words from this chapter, dictionary form: word|reading|English; no { } markup here)

## 問題
Q: Question about the plot, in easy Japanese (3–4 of them)
A: Short answer in Japanese
```
Questions never give away anything the reader has not been told, and never underline a hidden clue.

## Check
`python3 tools/lint.py novels/<novel> <chapter>` must report no ERROR. Look at every warning; "check reading" warnings are often dictionary quirks but may be real mistakes.
