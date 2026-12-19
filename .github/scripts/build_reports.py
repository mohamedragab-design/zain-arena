#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Match report pages for zainarena.site.

One page per finished match in the competitions we hold a league table for:
final score, both teams' league position and points, their recent form from our
own 30-day history, previous meetings between them, and the rest of that day's
results in the same competition. Every number comes from the app backend or
data/history.json - nothing is written from memory.

Run from the repository root, after build_pages.py and build_standings.py.
"""
import json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from build_pages import (BASE, esc, plural, tname, slugify, human_date, prune_sitemap,
                         short_date, page, APP, load_history)

try:
    from build_standings import EXTRA_AR
except Exception:
    EXTRA_AR = {}

DAYS_BACK = 7          # how far back to publish reports
MIN_TEAM_MATCHES = 2   # a team needs this many recorded matches for a real form line
CACHE = 'data/standings_cache.json'

CSS_EXTRA = """
.tbl{width:100%;border-collapse:collapse;margin:14px 0;font-size:15px}
.tbl th,.tbl td{padding:7px 6px;text-align:center;border-bottom:1px solid rgba(255,255,255,.1)}
.tbl th{font-size:13px;opacity:.7;font-weight:600}
.tbl td.tm{text-align:right;font-weight:600}
.tbl td.pt{font-weight:800;color:#c6ff3d}
.score{display:flex;align-items:center;justify-content:space-between;gap:12px;border:1px solid rgba(255,255,255,.14);border-radius:16px;padding:16px;margin:16px 0;background:rgba(255,255,255,.04)}
.score .side{display:flex;flex-direction:column;align-items:center;gap:6px;flex:1;min-width:0;text-align:center}
.score .side span{font-weight:700;font-size:15px}
.score .side img{width:44px;height:44px;object-fit:contain}
.score .num{font-size:34px;font-weight:900;color:#c6ff3d;white-space:nowrap}
.form{display:flex;gap:6px;flex-wrap:wrap}
.form i{font-style:normal;width:24px;height:24px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:800}
.form i.w{background:#2e7d32;color:#fff}.form i.d{background:#616161;color:#fff}.form i.l{background:#b3261e;color:#fff}
.note{font-size:14px;opacity:.75}
"""


def nm(name):
    n = str(name or '')
    return EXTRA_AR.get(n) or tname(n)


def load_standings():
    if not os.path.exists(CACHE):
        return {}
    try:
        return json.load(open(CACHE, encoding='utf-8'))
    except Exception:
        return {}


def team_form(dates, team, before_iso, limit=5):
    """Last results for a team before a given day, newest first."""
    out = []
    for iso in sorted(dates, reverse=True):
        if iso >= before_iso:
            continue
        for m in dates[iso]:
            if m.get('status') != 'finished':
                continue
            if m.get('home') != team and m.get('away') != team:
                continue
            hs, as_ = m.get('hs'), m.get('as')
            if hs is None or as_ is None:
                continue
            home = m.get('home') == team
            mine, theirs = (hs, as_) if home else (as_, hs)
            res = 'w' if mine > theirs else ('l' if mine < theirs else 'd')
            opp = m.get('away') if home else m.get('home')
            out.append({'iso': iso, 'res': res, 'score': '%d-%d' % (mine, theirs),
                        'opp': opp, 'home': home, 'league': m.get('league')})
            if len(out) >= limit:
                return out
    return out


def h2h(dates, a, b, before_iso, limit=3):
    out = []
    for iso in sorted(dates, reverse=True):
        if iso >= before_iso:
            continue
        for m in dates[iso]:
            if m.get('status') != 'finished':
                continue
            pair = {m.get('home'), m.get('away')}
            if pair == {a, b}:
                out.append({'iso': iso, 'home': m.get('home'), 'away': m.get('away'),
                            'hs': m.get('hs'), 'as': m.get('as')})
                if len(out) >= limit:
                    return out
    return out


def form_html(form):
    if not form:
        return '<span class="note">مفيش نتايج مسجّلة كفاية</span>'
    letters = {'w': 'ف', 'd': 'ت', 'l': 'خ'}
    return '<div class="form">%s</div>' % ''.join(
        '<i class="%s" title="%s">%s</i>' % (f['res'], esc(f['score']), letters[f['res']]) for f in form)


def main():
    hist = load_history()
    dates = hist.get('dates') or {}
    stand = load_standings()
    if not dates or not stand:
        print('reports: need history + standings, skipped')
        return

    rows_by_league = {}
    for lg_name, ent in stand.items():
        idx = {}
        for r in ent.get('rows') or []:
            idx[r['name']] = r
        rows_by_league[lg_name] = idx

    today = datetime.date.today()
    cutoff = (today - datetime.timedelta(days=DAYS_BACK)).isoformat()
    os.makedirs('reports', exist_ok=True)

    # first pass: decide which matches get a page, so pages can link to each other
    plan = {}
    for iso in sorted(dates, reverse=True):
        if iso < cutoff or iso > today.isoformat():
            continue
        for m in dates[iso]:
            if m.get('status') != 'finished' or m.get('hs') is None:
                continue
            if m.get('league') not in rows_by_league:
                continue
            home, away = m.get('home'), m.get('away')
            if not home or not away:
                continue
            if len(team_form(dates, home, iso)) < MIN_TEAM_MATCHES:
                continue
            if len(team_form(dates, away, iso)) < MIN_TEAM_MATCHES:
                continue
            slug = '%s-%s-%s' % (iso, slugify(home)[:28], slugify(away)[:28])
            plan[(iso, home, away)] = 'reports/%s.html' % slug

    made = []
    for iso in sorted(dates, reverse=True):
        if iso < cutoff or iso > today.isoformat():
            continue
        ms = dates[iso]
        by_league = {}
        for m in ms:
            if m.get('status') == 'finished' and m.get('hs') is not None:
                by_league.setdefault(m.get('league'), []).append(m)
        for lg_name, lms in by_league.items():
            table = rows_by_league.get(lg_name)
            if not table:
                continue
            for m in lms:
                home, away = m.get('home'), m.get('away')
                if not home or not away:
                    continue
                hf = team_form(dates, home, iso)
                af = team_form(dates, away, iso)
                if (iso, home, away) not in plan:
                    continue
                hs, as_ = m.get('hs'), m.get('as')
                if hs > as_:
                    verdict = 'فوز %s' % nm(home)
                elif hs < as_:
                    verdict = 'فوز %s' % nm(away)
                else:
                    verdict = 'تعادل'
                path = plan[(iso, home, away)]
                hr, ar = table.get(home), table.get(away)
                body = ['<style>%s</style>' % CSS_EXTRA,
                        '<h1>نتيجة مباراة %s و%s: %d-%d في %s</h1>' % (esc(nm(home)), esc(nm(away)), hs, as_, esc(lg_name)),
                        '<p>انتهت مباراة %s و%s يوم %s في %s بنتيجة %d-%d، يعني %s.</p>'
                        % (esc(nm(home)), esc(nm(away)), esc(human_date(iso)), esc(lg_name), hs, as_, esc(verdict)),
                        '<div class="score"><div class="side">%s<span>%s</span></div>'
                        '<div class="num" dir="ltr">%d - %d</div><div class="side"><span>%s</span>%s</div></div>'
                        % (('<img src="%s" alt="" loading="lazy">' % esc(m['home_logo'])) if m.get('home_logo') else '',
                           esc(nm(home)), hs, as_, esc(nm(away)),
                           ('<img src="%s" alt="" loading="lazy">' % esc(m['away_logo'])) if m.get('away_logo') else ''),
                        '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP]
                # league table context
                if hr or ar:
                    body.append('<h2>الموقع في جدول %s</h2>' % esc(lg_name))
                    body.append('<table class="tbl"><thead><tr><th>#</th><th>الفريق</th><th>ل</th><th>ف</th>'
                                '<th>ت</th><th>خ</th><th>له</th><th>عليه</th><th>ن</th></tr></thead><tbody>')
                    for r in (hr, ar):
                        if not r:
                            continue
                        body.append('<tr><td>%d</td><td class="tm">%s</td><td>%d</td><td>%d</td><td>%d</td>'
                                    '<td>%d</td><td>%d</td><td>%d</td><td class="pt">%d</td></tr>'
                                    % (r['rank'], esc(nm(r['name'])), r['played'], r['won'], r['drawn'],
                                       r['lost'], r['gf'], r['ga'], r['pts']))
                    body.append('</tbody></table>')
                    body.append('<p class="note">الجدول من آخر رصد للتطبيق، وبيتغيّر بعد كل جولة.</p>')
                # form
                body.append('<h2>آخر نتايج الفريقين قبل الماتش</h2>')
                body.append('<p><b>%s</b>: %s</p>' % (esc(nm(home)), form_html(hf)))
                body.append('<p><b>%s</b>: %s</p>' % (esc(nm(away)), form_html(af)))
                for label, form in ((nm(home), hf), (nm(away), af)):
                    items = []
                    for f in form:
                        items.append('%s %s (%s)' % (esc(short_date(f['iso'])), esc(f['score']),
                                                     'على أرضه' if f['home'] else 'بره'))
                    body.append('<p class="note">%s: %s</p>' % (esc(label), ' · '.join(items)))
                # h2h
                prev = h2h(dates, home, away, iso)
                if prev:
                    body.append('<h2>آخر مواجهات الفريقين</h2><ul class="rel">')
                    for p in prev:
                        body.append('<li>%s: %s %d-%d %s</li>' % (esc(human_date(p['iso'])), esc(nm(p['home'])),
                                                                   p['hs'], p['as'], esc(nm(p['away']))))
                    body.append('</ul>')
                # other results that day in the league
                others = [x for x in lms if x is not m][:6]
                if others:
                    body.append('<h2>بقية نتايج %s في نفس اليوم</h2><ul class="rel">' % esc(lg_name))
                    for x in others:
                        label = '%s %d-%d %s' % (esc(nm(x.get('home'))), x.get('hs'), x.get('as'),
                                                 esc(nm(x.get('away'))))
                        xp = plan.get((iso, x.get('home'), x.get('away')))
                        if xp:
                            body.append('<li><a href="%s">%s</a></li>' % (esc(xp.split('/')[-1]), label))
                        else:
                            body.append('<li>%s</li>' % label)
                    body.append('</ul>')
                # related
                rel = ['<h2>صفحات ليها علاقة</h2><ul class="rel">']
                for t in (home, away):
                    tp = 'teams/%s.html' % slugify(t)
                    if os.path.exists(tp):
                        rel.append('<li><a href="../%s">مباريات ونتايج %s</a></li>' % (esc(tp), esc(nm(t))))
                lp = 'leagues/%s.html' % slugify(lg_name)
                if os.path.exists(lp):
                    rel.append('<li><a href="../%s">كل مباريات %s</a></li>' % (esc(lp), esc(lg_name)))
                sp = 'standings/%s.html' % slugify(lg_name)
                if os.path.exists(sp):
                    rel.append('<li><a href="../%s">ترتيب %s كامل</a></li>' % (esc(sp), esc(lg_name)))
                rel.append('<li><a href="../matches/%s.html">مباريات ونتايج %s</a></li>' % (iso, esc(short_date(iso))))
                rel.append('<li><a href="../matches/">مباريات اليوم</a></li>')
                rel.append('</ul>')
                body.append(''.join(rel))
                open(path, 'w', encoding='utf-8').write(page(
                    path, 'نتيجة %s و%s %d-%d: ملخص المباراة | ZAIN ARENA' % (nm(home), nm(away), hs, as_),
                    'نتيجة مباراة %s و%s في %s انتهت %d-%d، مع ترتيب الفريقين في الجدول وآخر نتايجهم قبل الماتش.'
                    % (nm(home), nm(away), lg_name, hs, as_),
                    ''.join(body),
                    [('matches/', 'مباريات اليوم'), ('reports/', 'ملخصات المباريات'),
                     ('', '%s و%s' % (nm(home), nm(away)))]))
                made.append((path, iso, lg_name, home, away, hs, as_))

    # hub
    body = ['<h1>ملخصات المباريات</h1>',
            '<p>%s، كل واحدة بنتيجتها وترتيب الفريقين في الجدول وآخر نتايجهم قبل الماتش.</p>'
            % plural(len(made), 'ملخص مباراة واحد', 'ملخصين', 'ملخصات مباريات', 'ملخص مباراة'),
            '<style>%s</style>' % CSS_EXTRA]
    cur = None
    for path, iso, lg_name, home, away, hs, as_ in made[:120]:
        if iso != cur:
            body.append('<h2>%s</h2>' % esc(human_date(iso)))
            cur = iso
        body.append('<p><a href="%s">%s %d-%d %s</a> <span class="note">· %s</span></p>'
                    % (path.split('/')[-1], esc(nm(home)), hs, as_, esc(nm(away)), esc(lg_name)))
    body.append('<p><a href="../matches/">مباريات اليوم</a> · <a href="../standings/">ترتيب البطولات</a> · '
                '<a href="../news/">آخر الأخبار</a></p>')
    open('reports/index.html', 'w', encoding='utf-8').write(page(
        'reports/', 'ملخصات مباريات كرة القدم بنتايجها | ZAIN ARENA',
        'ملخصات مباريات كرة القدم: النتيجة، ترتيب الفريقين، آخر نتايجهم قبل الماتش، وباقي نتايج البطولة. من ZAIN ARENA.',
        ''.join(body), [('matches/', 'مباريات اليوم'), ('reports/', 'ملخصات المباريات')]))

    # sitemap
    import re as _re
    sm_path = 'sitemap.xml'
    if os.path.exists(sm_path):
        sm = open(sm_path, encoding='utf-8').read()
        have = set(_re.findall(r'<loc>([^<]+)</loc>', sm))
        added = []
        urls = [p for p, *_ in made] + ['reports/']
        for path in urls:
            u = BASE + '/' + path
            if u in have:
                continue
            sm = sm.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod>'
                            '<changefreq>weekly</changefreq><priority>0.6</priority></url></urlset>'
                            % (u, today.isoformat()))
            have.add(u)
            added.append(u)
        sm = prune_sitemap(sm)
        open(sm_path, 'w', encoding='utf-8').write(sm)
        print('reports:', len(made), '| new sitemap urls:', len(added), '| sitemap total:', sm.count('<loc>'))
        if added:
            try:
                from build_pages import ping_indexnow
                ping_indexnow(added[:200])
            except Exception as e:
                print('indexnow skipped:', repr(e))
    else:
        print('reports:', len(made), '| no sitemap')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('build_reports failed:', repr(e))
        sys.exit(0)
