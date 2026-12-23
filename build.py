#!/usr/bin/env python3
"""يبني صفحات الحلقات + الصفحة الرئيسية + sitemap من episodes.json.
لإضافة حلقة: ضيف عنصر في episodes.json وشغّل: python3 build.py
"""
import json, re, pathlib, datetime

D = pathlib.Path(__file__).parent
eps = sorted(json.loads((D / 'episodes.json').read_text(encoding='utf-8')), key=lambda e: e['num'])
by_num = {e['num']: e for e in eps}
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] for c in str(n))
SITE = 'https://shadowfox7391x.github.io/hikayat-soura/'

PAGE = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{doc_title}</title>
<meta name="description" content="{meta_desc}">
<meta name="theme-color" content="#0b1728">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230b1728'/%3E%3Cpath d='M32 14l4.6 10.4L47 27l-7.6 7 2 11-9.4-5.6L22.6 45l2-11-7.6-7 10.4-2.6z' fill='%23f0cf95'/%3E%3C/svg%3E">
<link rel="stylesheet" href="style.css">
</head>
<body>

<nav class="topbar">
  <div class="wrap">
    <a class="brand" href="index.html">حكاية سورة</a>
    <a class="back" href="index.html">→ الرئيسية</a>
  </div>
</nav>

<main class="wrap">
  <header class="ep-head">
    <h1>الحلقة {ordinal}: {headline}</h1>
    <p>{sub}</p>
  </header>

  <div class="player">
    <video controls playsinline preload="metadata" poster="{cover}">
      <source src="{video}" type="video/mp4">
      متصفحك مش بيدعم تشغيل الفيديو.
    </video>
  </div>

  <section class="section">
    <h2 class="section-title">الآيات والشرح</h2>
    <p class="section-sub">اقرأ الآية، وبعدها الشرح بكلام سهل.</p>

{verses}
    <p class="source">الشرح من التفسير الميسّر وابن كثير</p>
  </section>

  <nav class="ep-nav">
    <a class="btn btn--ghost btn--small" href="index.html">كل الحلقات</a>
{nav}
  </nav>
</main>

<footer class="site-footer">
  <p><strong>حكاية سورة</strong> — تفسير مبسّط للقرآن للأطفال</p>
  <p>الشرح من التفسير الميسّر وابن كثير</p>
  <!-- قنواتنا: مخفية لحد ما محمد يحدد اللينكات. لتشغيلها: شيل data-hidden من div وشيل data-hidden من الزرار اللي عايزه وحط اللينك في href -->
  <div class="social" data-hidden>
    <span class="social-title">قنواتنا</span>
    <div class="social-links">
      <!-- تيك توك (سلسلة الأمثال، مش للسلسلة دي): https://www.tiktok.com/@hekayatmasal -->
      <a class="social-btn" data-hidden href="#" target="_blank" rel="noopener">تيك توك</a>
      <a class="social-btn" data-hidden href="#" target="_blank" rel="noopener">يوتيوب</a>
    </div>
  </div>
</footer>

</body>
</html>
'''

VERSE = '''    <article class="verse">
      <span class="num">{n}</span>
      <p class="ayah">{text}</p>
      <p class="explain">{explain}</p>
    </article>
'''

CARD = '''        <li>
          <a class="ep-card" href="baqarah-{num}.html">
            <img class="ep-thumb" src="baqarah_ep{num}_cover.png" alt="غلاف الحلقة {ordinal}" width="96" height="150">
            <div class="ep-body">
              <span class="ep-num">الحلقة {num_ar}</span>
              <h3 class="ep-title">{card_title}</h3>
              <p class="meta">{card_meta}</p>
            </div>
            <span class="ep-go">شاهد</span>
          </a>
        </li>
'''

def range_words(card_meta):
    m = re.match(r'(الآيات|الآية)\s+(\S+?)[–-](\S+)', card_meta)
    if m: return f'الآيات {m.group(2)} إلى {m.group(3)}'
    m = re.match(r'(الآيات|الآية)\s+(\S+)', card_meta)
    return f'{m.group(1)} {m.group(2)}'

def duration_of(card_meta):
    return card_meta.split('·')[-1].strip()

def build_page(e):
    nav = []
    prev = by_num.get(e['num'] - 1)
    nxt = by_num.get(e['num'] + 1)
    if prev: nav.append(f'    <a class="btn btn--ghost btn--small" href="baqarah-{prev["num"]}.html">→ الحلقة {prev["ordinal"]}</a>')
    if nxt: nav.append(f'    <a class="btn btn--ghost btn--small" href="baqarah-{nxt["num"]}.html">← الحلقة {nxt["ordinal"]}</a>')
    else: nav.append('    <span class="soon">الحلقة الجاية قريبًا</span>')
    verses = '\n'.join(VERSE.format(**v) for v in e['verses'])
    html = PAGE.format(doc_title=e['doc_title'], meta_desc=e['meta_desc'], ordinal=e['ordinal'],
                       headline=e['headline'], sub=e['sub'], cover=f'baqarah_ep{e["num"]}_cover.png',
                       video=f'baqarah_ep{e["num"]}.mp4', verses=verses, nav='\n'.join(nav))
    (D / f'baqarah-{e["num"]}.html').write_text(html, encoding='utf-8')

def build_index():
    p = D / 'index.html'
    s = p.read_text(encoding='utf-8')
    last = eps[-1]
    feat = f'''      <article class="feature">
        <div class="feature-cover">
          <img src="baqarah_ep{last["num"]}_cover.png" alt="غلاف الحلقة {last["ordinal"]}: سورة البقرة — {range_words(last["card_meta"])}" width="540" height="960">
        </div>
        <div class="feature-body">
          <span class="chip chip--new">جديد</span>
          <h2>{last["card_title"]}</h2>
          <p>{last.get("desc","")}</p>
          <p class="meta">الحلقة {ar(last["num"])} · سورة البقرة · {duration_of(last["card_meta"])}</p>
          <a class="btn btn--small" href="baqarah-{last["num"]}.html">شاهد الحلقة</a>
        </div>
      </article>'''
    cards = '\n'.join(CARD.format(num=e['num'], num_ar=ar(e['num']), ordinal=e['ordinal'],
                                  card_title=e['card_title'], card_meta=e['card_meta']) for e in eps)
    s = re.sub(r'(<!--FEATURED:START-->).*?(<!--FEATURED:END-->)', lambda m: m.group(1) + '\n' + feat + '\n      ' + m.group(2), s, flags=re.S)
    s = re.sub(r'(<!--EPS:START-->).*?(<!--EPS:END-->)', lambda m: m.group(1) + '\n' + cards + '      ' + m.group(2), s, flags=re.S)
    p.write_text(s, encoding='utf-8')

def build_sitemap():
    rows = []
    for e in eps:
        d = e.get('date', '2026-12-23')
        rows.append(f'''  <url>
    <loc>{SITE}baqarah-{e['num']}.html</loc>
    <lastmod>{d}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>''')
    idx_date = max(e.get('date', '2026-12-23') for e in eps)
    sm = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE}</loc>
    <lastmod>{idx_date}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
{chr(10).join(rows)}
</urlset>
'''
    (D / 'sitemap.xml').write_text(sm, encoding='utf-8')

if __name__ == '__main__':
    for e in eps: build_page(e)
    build_index()
    build_sitemap()
    print(f'built {len(eps)} pages + index + sitemap')
