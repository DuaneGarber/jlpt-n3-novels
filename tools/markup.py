"""Chapter format: parsing, kanji levels and the furigana rule. Used by lint.py and build.py.

A chapter file is Markdown-like text:
  # title                 (first line, no chapter number)
  body paragraphs, one per line, blank lines ignored; '***' is a scene break
  ## 新しい漢字           lines:  漢字|よみ|English|example word|example reading
  ## 言葉                 lines:  言葉|よみ|English
  ## 問題                 lines:  Q: ...  then  A: ...
Furigana is written {漢字|かんじ}. Okurigana stays outside: {返|かえ}す.
Every occurrence of a taught or off-list kanji is written this way; the build
decides which ones are displayed.
"""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
KANJI = re.compile(r'[\u3400-\u9fff]')
RUBY = re.compile(r'\{([^|{}]+)\|([^|{}]+)\}')
SHOW_FIRST = 3   # a taught word shows furigana this many times per chapter
_k = json.loads((ROOT/'reader/known-kanji.json').read_text())
KNOWN = set(_k['n5']+_k['n4']+_k['n3_known'])
HEADS = {'新しい漢字':'kanji', '言葉':'words', '問題':'quiz'}

def novels():
    return sorted(p.parent for p in (ROOT/'novels').glob('*/novel.json'))

class Novel:
    def __init__(self, d):
        self.dir = pathlib.Path(d); self.meta = json.loads((self.dir/'novel.json').read_text())
        self.new = {int(k): v for k, v in self.meta['new_kanji'].items()}
        self.taught = set(''.join(self.new.values()))
        self.intro = {c: n for n, v in self.new.items() for c in v}
    def path(self, n): return self.dir/'chapters'/f'{n:02d}.md'
    def chapters(self): return [n for n in sorted(self.new) if self.path(n).exists()]

def parse(path):
    ch = {'title':'', 'body':[], 'kanji':[], 'words':[], 'quiz':[]}; sec = 'body'
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        if not line: continue
        if line.startswith('# '): ch['title'] = line[2:].strip(); continue
        if line.startswith('## '):
            sec = HEADS.get(line[3:].strip())
            if not sec: raise ValueError('unknown section: '+line)
            continue
        if sec in ('kanji','words'): ch[sec].append([x.strip() for x in line.split('|')])
        elif sec == 'quiz':
            if line[:2] == 'Q:': ch['quiz'].append([line[2:].strip(), ''])
            elif line[:2] == 'A:': ch['quiz'][-1][1] = line[2:].strip()
            else: raise ValueError('quiz line needs Q: or A: '+line)
        else: ch['body'].append(line)
    return ch

def plain(s): return RUBY.sub(r'\1', s)

def shown(base, reading, seen):
    """True if this occurrence displays furigana. `seen` is a per-chapter dict."""
    if any(c not in KNOWN and c not in seen['taught'] for c in KANJI.findall(base)): return True
    k = (base, reading); seen[k] = seen.get(k, 0)+1
    return seen[k] <= SHOW_FIRST
