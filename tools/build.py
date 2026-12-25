#!/usr/bin/env python3
"""Build site/index.html, one self-contained page with every novel in novels/."""
import html, re
from markup import *

def ruby(s, seen):
    out, pos = '', 0
    for m in RUBY.finditer(s):
        cls = '' if shown(m[1], m[2], seen) else ' class="f"'
        out += html.escape(s[pos:m.start()]) + f'<ruby{cls}>{html.escape(m[1])}<rt>{html.escape(m[2])}</rt></ruby>'; pos = m.end()
    return out + html.escape(s[pos:])

def chapter(nv, n, chs):
    slug = nv.meta['slug']; c = parse(nv.path(n)); fresh = lambda: {'taught': nv.taught}
    seen = fresh(); e = html.escape
    story = ''.join('<hr>' if l == '***' else f'<p>{ruby(l, seen)}</p>' for l in c['body'])
    a = ''
    rows, head = c['kanji'], '新しい漢字'
    if not rows:   # a chapter that teaches nothing new reviews the latest kanji it uses
        body = plain(''.join(c['body'])); head = '復習の漢字'
        rows = [r for k in range(n-1, 0, -1) for r in parse(nv.path(k))['kanji'] if r[0] in body][:8]
    if rows:
        a += f'<h3>{head}</h3><ul class="kj">' + ''.join(f'<li><b>{e(k)}</b><span>{e(r)} <small>{e(en)}</small><br><small>{e(w)}（{e(wr)}）</small></span></li>' for k, r, en, w, wr in rows) + '</ul>'
    a += '<h3>言葉</h3><ul class="wd">' + ''.join(f'<li><span>{e(w)}' + (f'<small>{e(r)}</small>' if r != w else '') + f'</span><small lang="en">{e(en)}</small></li>' for w, r, en in c['words']) + '</ul>'
    a += '<h3>問題</h3><ol class="qz">' + ''.join(f'<li>{ruby(q, fresh())}<details><summary>答え</summary>{ruby(x, fresh())}</details></li>' for q, x in c['quiz']) + '</ol>'
    nav = (f'<a href="#{slug}-{n-1}">前の章へ</a>' if n-1 in chs else '<a href="#">もくじ</a>') + (f'<a class="go" href="#{slug}-{n+1}">次の章へ</a>' if n+1 in chs else '')
    return f'<article class="chapter" id="c-{slug}-{n}" data-novel="{slug}" hidden><div class="ch"><header><p>第{n}章</p><h2>{ruby(c["title"], fresh())}</h2></header><div class="story">{story}</div></div><div class="after"><div>{a}</div></div><nav class="nav">{nav}</nav></article>', c['title']

home, arts = '', ''
for d in novels():
    nv = Novel(d); m = nv.meta; chs = nv.chapters(); f = lambda: {'taught': nv.taught}
    # publish only the unbroken run from chapter 1
    chs = [n for i, n in enumerate(chs) if n == i+1 and n <= m.get('published', 99)]
    toc = ''
    for n in chs:
        h, title = chapter(nv, n, chs); arts += h+'\n'
        toc += f'<li><a href="#{m["slug"]}-{n}"><span class="n">第{n}章</span><span class="b">{ruby(title, f())}<span class="k">{nv.new[n]}</span></span></a></li>'
    cover = (d/'cover.svg').read_text() if (d/'cover.svg').exists() else ''
    left = m['total_chapters']-len(chs)
    note = f'<p class="note" lang="en">{len(chs)} of {m["total_chapters"]} chapters so far.</p>' if left else ''
    home += f'<section><div class="cover"><div class="t"><h1>{ruby(m["title"], f())}</h1><p lang="en">{html.escape(m["title_en"])} · {html.escape(m["level"])}</p></div>{cover}</div><div class="wrap"><a class="go" data-novel="{m["slug"]}" href="#{m["slug"]}-1">読む</a><p>{ruby(m["blurb"], f())}</p><p class="note" lang="en">{html.escape(m["blurb_en"])} Tap a word while reading to show or hide its furigana.</p><ol class="toc">{toc}</ol>{note}</div></section>'
t = (ROOT/'site/template.html').read_text().replace('<!--HOME-->', home).replace('<!--CHAPTERS-->', arts)
(ROOT/'site/index.html').write_text(t); print('site/index.html', len(t)//1024, 'KB')
