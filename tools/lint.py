#!/usr/bin/env python3
"""Check chapters against the reader's kanji list.  tools/lint.py <novel dir> [chapter ...]
With no chapter numbers, checks everything and adds the whole-book reuse report.
Reading checks need: pip install sudachipy sudachidict_core"""
import sys, re, collections
from markup import *
try:
    from sudachipy import Dictionary, SplitMode
    TOK = Dictionary(dict='core').tokenizer()
except Exception: TOK = None
NAMES = set('なお ただし はる あきら はこ'.split())   # names etc. the dictionary reads differently
hira = lambda s: ''.join(chr(ord(c)-96) if 'ァ' <= c <= 'ヶ' else c for c in s)

def reading_mismatches(line):
    text, spans = '', []
    pos = 0
    for m in RUBY.finditer(line):
        text += line[pos:m.start()]; spans.append((len(text), len(text)+len(m[1]), m[2])); text += m[1]; pos = m.end()
    text += line[pos:]
    out = []
    for t in TOK.tokenize(text, SplitMode.C):
        b, e = t.begin(), t.end(); inside = [s for s in spans if s[0] < e and s[1] > b]
        if not inside or any(s[0] < b or s[1] > e for s in inside): continue
        got, i = '', b
        for s in inside: got += text[i:s[0]]+s[2]; i = s[1]
        got = hira(got+text[i:e]); want = hira(t.reading_form())
        if not KANJI.search(got) and got != want and got not in NAMES: out.append(f'{t.surface()}: {got} / dictionary {want}')
    return out

def list_ok(word, reading):
    if not TOK: return True
    return hira(''.join(t.reading_form() for t in TOK.tokenize(word, SplitMode.C))) == hira(reading)

def check(nv, n):
    ch = parse(nv.path(n)); E, W = [], []
    allowed = {c for c, k in nv.intro.items() if k <= n}
    body = ch['body']; lines = [ch['title']]+body+[x for q in ch['quiz'] for x in q]
    off = collections.Counter()
    for ln in lines:
        bare = RUBY.sub('', ln)
        if '{' in bare or '}' in bare: E.append('broken markup: '+ln[:40])
        for c in KANJI.findall(bare):
            if c not in KNOWN: E.append(f'{c} has no furigana markup: …{ln[max(0,ln.find(c)-8):ln.find(c)+8]}…')
        for b, r in RUBY.findall(ln):
            if re.search(r'[^ぁ-ゖァ-ヺー]', r): E.append(f'reading is not kana: {b}|{r}')
            if not KANJI.search(b): E.append(f'markup without kanji: {b}')
            for c in KANJI.findall(b):
                if c in nv.taught and c not in allowed: E.append(f'{c} ({b}) is not taught until chapter {nv.intro[c]}: use kana or another word')
                elif c not in KNOWN and c not in nv.taught: off[c] += 1
        for m in re.finditer(r'[A-Za-z0-9０-９]+', plain(ln)): W.append('ASCII or digit in story: '+m[0])
        for nm, r in nv.meta.get('names', {}).items():
            if nm in bare: E.append(f'name without markup: {nm}')
        for b, r in RUBY.findall(ln):
            want = nv.meta.get('names', {}).get(b)
            if want and r != want: E.append(f'name reading: {b} is {want}, not {r}')
            if re.search(r'[ぁ-ゖ]$', b): W.append('okurigana inside markup: '+b)
    text = plain(''.join(body)); cnt = collections.Counter(text)
    for c in nv.new[n]:
        if cnt[c] < 3: E.append(f'new kanji {c} appears {cnt[c]}x in the body, needs 3+')
    if nv.new[n] and [k[0] for k in ch['kanji']] != list(nv.new[n]):
        E.append('新しい漢字 list must be exactly, in order: '+' '.join(nv.new[n]))
    for row in ch['kanji']:
        if len(row) != 5: E.append('kanji row needs 5 fields: '+'|'.join(row))
        elif not list_ok(row[3], row[4]): W.append(f'list reading? {row[3]} {row[4]}')
    for row in ch['words']:
        if len(row) == 3 and not list_ok(row[0], row[1]): W.append(f'list reading? {row[0]} {row[1]}')
        if len(row) != 3: E.append('word row needs 3 fields: '+'|'.join(row))
        elif row[0].rstrip('するなだの')[:2] not in text and row[0][:1] not in text: W.append('word not in body: '+row[0])
    if not 6 <= len(ch['words']) <= 14: E.append(f"言葉 has {len(ch['words'])} rows, want 8-12")
    if not 3 <= len(ch['quiz']) <= 5 or any(not a for _, a in ch['quiz']): E.append('問題 needs 3-4 Q/A pairs')
    due = [c for d in ((1, 3, 7) if n < 20 else (1, 2, 3, 5, 9)) for c in nv.new.get(n-d, '')]
    miss = [c for c in due if not cnt[c]]
    if due and len(miss) > len(due)*.25: E.append(f'reuse: only {len(due)-len(miss)}/{len(due)} due kanji used; missing '+''.join(miss))
    elif miss: W.append('due kanji not reused (ok, but use if natural): '+''.join(miss))
    if len(off) > 12: E.append(f'{len(off)} off-list kanji, max 12: '+''.join(off))
    elif off: W.append('off-list kanji (always furigana): '+' '.join(f'{c}{k}' for c, k in off.items()))
    if not 2200 <= len(text) <= 3400: E.append(f'body is {len(text)} characters, want 2300-3200')
    for ln in body:
        for s in re.split(r'(?<=[。？！])', plain(ln)):
            if len(s) > 50: W.append(f'long sentence ({len(s)}): {s[:30]}…')
    if TOK:
        for m in sorted({m for ln in lines for m in reading_mismatches(ln)}): W.append('check reading  '+m)
    else: W.append('sudachipy missing: readings not checked')
    return E, W, len(text), cnt

if __name__ == '__main__':
    nv = Novel(sys.argv[1]); sel = [int(x) for x in sys.argv[2:]] or nv.chapters(); bad = 0; tot = {}
    for n in sel:
        try: E, W, size, tot[n] = check(nv, n)
        except (ValueError, IndexError) as x: print(f'== chapter {n}: FAIL, format: {x}'); bad += 1; continue
        bad += len(E)
        print(f'== chapter {n}: {"FAIL" if E else "ok"} ({size} chars, new {nv.new[n] or "-"})')
        for x in dict.fromkeys(E): print('  ERROR', x)
        for x in dict.fromkeys(W): print('  warn ', x)
    if len(sys.argv) == 2:
        spread = {c: sum(1 for n in tot if tot[n][c]) for c in nv.intro if nv.intro[c] in tot}
        print('chapters each taught kanji appears in, lowest first:')
        print(' '.join(f'{c}{k}' for c, k in sorted(spread.items(), key=lambda x: x[1])))
    sys.exit(bool(bad))
