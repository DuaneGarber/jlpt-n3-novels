# JLPT N3 novels

Original Japanese novels written for one reader's kanji level, with a phone-friendly reading page.

- `reader/known-kanji.json`: kanji the reader already knows
- `novels/NN-name/`: one folder per novel: `novel.json` (title, kanji taught per chapter), `chapters/NN.md`, `cover.svg`, and `SPOILERS-*.md` (**plot and ending, don't open before reading**)
- `STYLE.md`: level, furigana and file-format rules; `WORKFLOW.md`: briefs for drafting and checking
- `tools/lint.py novels/NN-name [chapter]`: checks kanji level, reuse, readings (`pip install sudachipy sudachidict_core`)
- `tools/build.py`: builds `site/index.html`, one page with every novel

To add a novel, copy the folder layout under `novels/02-…`, write its plan and `novel.json`, and run the same steps. The page lists every novel it finds.
