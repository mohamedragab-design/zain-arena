#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""League standings pages for zainarena.site.

Builds /standings/index.html and /standings/<slug>.html from the standings the
app backend returns for a real finished match in each competition. Every number
on the page comes from the backend; nothing is estimated.

Cached in data/standings_cache.json so a sync only refetches the leagues that
actually played since the last run. Run from the repository root, after
build_pages.py.
"""
import json, os, sys, ssl, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from build_pages import (BASE, TZ, BACKEND, esc, plural, tname, slugify, prune_sitemap,
                         human_date, short_date, page, APP)

EXTRA_AR = {
    # African and Arab clubs
    'ES Tunis': 'الترجي التونسي', 'Esperance Tunis': 'الترجي التونسي',
    'CS Sfaxien': 'النادي الصفاقسي', 'Club Africain': 'النادي الإفريقي',
    'Renaissance Berkane': 'نهضة بركان', 'FAR Rabat': 'الجيش الملكي',
    'Maghreb Fès': 'المغرب الفاسي', 'USM Alger': 'اتحاد الجزائر',
    'CR Belouizdad': 'شباب بلوزداد', 'Al Ahli Tripoli': 'الأهلي طرابلس',
    'Al Hilal Omdurman': 'الهلال السوداني', 'Abu Qair Semad': 'أبو قير للأسمدة',
    'Enppi': 'إنبي', 'Horoya': 'هورويا', 'Colombe': 'كولومبيه',
    'Réal Bamako': 'ريال باماكو', 'Nouadhibou': 'نواذيبو', 'AC Douane': 'الجمارك',
    'ASC Kara': 'كارا', 'Azam': 'أزام', 'Orlando Pirates': 'أورلاندو بيراتس',
    'Red Arrows': 'ريد أروز', 'Maniema Union': 'مانيما يونيون',
    'Singida Black Stars': 'سينجيدا بلاك ستارز', 'Simba': 'سيمبا',
    'Young Africans': 'يانج أفريكانز', 'Black Bulls Maputo': 'بلاك بولز مابوتو',
    'Petro de Luanda': 'بترو أتلتيكو', '1º de Agosto': 'أول أغوستو',
    'Wiliete': 'ويليتي', 'Durban City': 'ديربان سيتي',
    # German
    '1. FC Köln': 'كولن', '1899 Hoffenheim': 'هوفنهايم', 'FC Augsburg': 'أوجسبورج',
    'FC Schalke 04': 'شالكه', 'FSV Mainz 05': 'ماينز', 'SC Freiburg': 'فرايبورج',
    'SC Paderborn 07': 'بادربورن', 'SV Elversberg': 'إلفرسبيرج', 'VfB Stuttgart': 'شتوتغارت',
    'Bayern München': 'بايرن ميونخ', 'Borussia Mönchengladbach': 'مونشنغلادباخ',
    'Hamburger SV': 'هامبورج', 'Union Berlin': 'يونيون برلين', 'Werder Bremen': 'فيردر بريمن',
    'Bayer Leverkusen': 'باير ليفركوزن', 'Eintracht Frankfurt': 'أينتراخت فرانكفورت',
    'Borussia Dortmund': 'بوروسيا دورتموند', 'RB Leipzig': 'لايبزيج',
    # Italian, Spanish, English, French
    'AS Roma': 'روما', 'Frosinone': 'فروزينوني', 'Paris FC': 'باريس إف سي',
    'Estac Troyes': 'تروا', 'Le Mans': 'لومان', 'Stade Brestois 29': 'بريست',
    'Hull City': 'هال سيتي', 'Ipswich': 'إبسويتش',
    # Turkish
    'Başakşehir': 'باشاك شهير', 'Beşiktaş': 'بشكتاش', 'Eyüpspor': 'أيوب سبور',
    'Erzurumspor FK': 'أرضروم سبور', 'Gaziantep FK': 'غازي عنتاب',
    'Gençlerbirliği S.K.': 'جينتشلاربيرليغي', 'Kocaelispor': 'كوجالي سبور',
    'Çorum FK': 'تشوروم', 'Amed': 'آمد',
}

CACHE = 'data/standings_cache.json'
MIN_ROWS = 5


def api(path):
    url = '%s/%s' % (BACKEND, path)
    req = urllib.request.Request(url, headers={'User-Agent': 'zainarena-site-build'})
    try:
        raw = urllib.request.urlopen(req, timeout=30).read()
    except Exception:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        raw = urllib.request.urlopen(req, timeout=30, context=ctx).read()
    return json.loads(raw.decode('utf-8'))


def day_matches(iso):
    d = api('client/matches?date=%s&tz=%s' % (iso, TZ)).get('data') or {}
    ms = (d.get('live') or d.get('live_matches') or []) + \
         (d.get('scheduled') or d.get('upcoming') or []) + \
         (d.get('finished') or d.get('finished_matches') or [])
    return ms


def scan(days_back):
    """league name -> latest finished match id, scanning back over recent days."""
    today = datetime.date.today()
    found = {}
    for back in range(days_back):
        iso = (today - datetime.timedelta(days=back)).isoformat()
        try:
            ms = day_matches(iso)
        except Exception as e:
            print('scan skip', iso, repr(e))
            continue
        for m in ms:
            lg = m.get('league') or {}
            name = lg.get('name_ar') or lg.get('name')
            if not name:
                continue
            ent = found.setdefault(name, {'league_id': lg.get('id'), 'match_id': None, 'last': ''})
            if m.get('status') == 'finished' and iso >= ent['last']:
                ent['last'] = iso
                ent['match_id'] = m.get('id')
    return found


def load_cache():
    if os.path.exists(CACHE):
        try:
            return json.load(open(CACHE, encoding='utf-8'))
        except Exception:
            return {}
    return {}


def rows_of(match_id):
    d = api('client/matches/%s' % match_id).get('data') or {}
    rows = d.get('standings') or []
    out = []
    for r in rows:
        try:
            out.append({
                'rank': int(r.get('rank') or 0),
                'team_id': r.get('team_id'),
                'name': r.get('name_ar') or r.get('name') or '',
                'played': int(r.get('played') or 0),
                'won': int(r.get('won') or 0),
                'drawn': int(r.get('drawn') or 0),
                'lost': int(r.get('lost') or 0),
                'gf': int(r.get('goals_for') or 0),
                'ga': int(r.get('goals_against') or 0),
                'gd': int(r.get('goal_diff') or 0),
                'pts': int(r.get('points') or 0),
            })
        except Exception:
            continue
    out.sort(key=lambda r: (r['rank'] or 999, -r['pts']))
    return out


def tname2(name):
    n = str(name or '')
    return EXTRA_AR.get(n) or tname(n)


def team_link(name):
    s = slugify(name)
    p = 'teams/%s.html' % s
    return p if os.path.exists(p) else None


def table_html(rows, highlight=None):
    head = ('<table class="tbl"><thead><tr><th>#</th><th>الفريق</th><th>ل</th><th>ف</th>'
            '<th>ت</th><th>خ</th><th>له</th><th>عليه</th><th>+/-</th><th>ن</th></tr></thead><tbody>')
    body = [head]
    for r in rows:
        nm = tname2(r['name'])
        link = team_link(r['name'])
        cell = ('<a href="../%s">%s</a>' % (esc(link), esc(nm))) if link else esc(nm)
        cls = ' class="me"' if highlight and r['rank'] == highlight else ''
        body.append('<tr%s><td>%d</td><td class="tm">%s</td><td>%d</td><td>%d</td><td>%d</td>'
                    '<td>%d</td><td>%d</td><td>%d</td><td dir="ltr">%+d</td><td class="pt">%d</td></tr>'
                    % (cls, r['rank'], cell, r['played'], r['won'], r['drawn'], r['lost'],
                       r['gf'], r['ga'], r['gd'], r['pts']))
    body.append('</tbody></table>')
    return ''.join(body)


def insights(name, rows):
    played = sum(r['played'] for r in rows) // 2
    goals = sum(r['gf'] for r in rows)
    lead = rows[0]
    att = max(rows, key=lambda r: (r['gf'], -r['played']))
    dfn = min([r for r in rows if r['played'] > 0] or rows, key=lambda r: (r['ga'], -r['played']))
    gd = max(rows, key=lambda r: r['gd'])
    out = ['<div class="box"><p>البطولة دي فيها %s، ولعبوا %s سجّلوا خلالها %d هدف (بمتوسط %.2f هدف في المباراة). '
           'المتصدّر %s برصيد %d نقطة، وأقوى هجوم %s بـ%d هدف، وأقوى دفاع %s استقبل %d هدف بس، '
           'وأكبر فارق أهداف لصالح %s (%+d).</p></div>'
           % (plural(len(rows), 'فريق واحد', 'فريقين', 'فرق', 'فريق'),
              plural(played, 'مباراة واحدة', 'مباراتين', 'مباريات', 'مباراة'), goals,
              (goals / played if played else 0),
              esc(tname2(lead['name'])), lead['pts'], esc(tname2(att['name'])), att['gf'],
              esc(tname2(dfn['name'])), dfn['ga'], esc(tname2(gd['name'])), gd['gd'])]
    if len(rows) >= 6:
        top = rows[:4]
        bottom = rows[-3:]
        out.append('<p>مراكز المقدمة حاليًا: %s. آخر ثلاثة مراكز: %s.</p>'
                   % ('، '.join('%s (%d)' % (esc(tname2(r['name'])), r['pts']) for r in top),
                      '، '.join('%s (%d)' % (esc(tname2(r['name'])), r['pts']) for r in bottom)))
    out.append('<p class="note">الأرقام دي من آخر جدول رصده التطبيق لبطولة %s، وبتتحدّث تلقائيًا بعد كل جولة. '
               'لو الجدول مش محدّث عندك، افتح التطبيق واعمل تحديث.</p>' % esc(name))
    return ''.join(out)


CSS_EXTRA = """
.tbl{width:100%;border-collapse:collapse;margin:14px 0;font-size:15px}
.tbl th,.tbl td{padding:7px 6px;text-align:center;border-bottom:1px solid rgba(255,255,255,.1)}
.tbl th{font-size:13px;opacity:.7;font-weight:600}
.tbl td.tm{text-align:right;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:190px}
.tbl td.pt{font-weight:800;color:#c6ff3d}
.tbl tr.me td{background:rgba(198,255,61,.1)}
.note{font-size:14px;opacity:.75}
.lgrid a{display:block;border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:10px 14px;margin:8px 0;background:rgba(255,255,255,.03)}
.lgrid a b{color:#fff}
"""


def main():
    today = datetime.date.today().isoformat()
    cache = load_cache()
    if not cache:
        found = scan(7)
    else:
        found = scan(2)  # today + yesterday is enough to catch every league that played
    for name, ent in found.items():
        if not ent.get('match_id'):
            continue
        old = cache.get(name) or {}
        if old.get('match_id') == ent['match_id'] and old.get('rows'):
            continue
        try:
            rows = rows_of(ent['match_id'])
        except Exception as e:
            print('standings skip', name, repr(e))
            continue
        if len(rows) < MIN_ROWS:
            continue
        cache[name] = {'league_id': ent.get('league_id'), 'match_id': ent['match_id'],
                       'rows': rows, 'fetched_at': datetime.datetime.utcnow().isoformat() + 'Z'}

    if not cache:
        print('standings: nothing to publish')
        return

    os.makedirs('standings', exist_ok=True)
    new_urls = []
    index_rows = []
    for name in sorted(cache):
        ent = cache[name]
        rows = ent.get('rows') or []
        if len(rows) < MIN_ROWS:
            continue
        slug = slugify(name)
        path = 'standings/%s.html' % slug
        body = ['<h1>ترتيب %s</h1>' % esc(name),
                '<p>جدول ترتيب %s كامل بالنقاط والأهداف، من نفس البيانات اللي التطبيق بيعرضها. '
                'الصفحة بتتحدّث لوحدها بعد كل جولة.</p>' % esc(name),
                '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP,
                '<style>%s</style>' % CSS_EXTRA,
                table_html(rows),
                insights(name, rows)]
        rel = ['<h2>صفحات ليها علاقة</h2><ul class="rel">']
        lp = 'leagues/%s.html' % slug
        if os.path.exists(lp):
            rel.append('<li><a href="../%s">مباريات ونتايج %s</a></li>' % (esc(lp), esc(name)))
        rel.append('<li><a href="../matches/">مباريات اليوم ونتايجها</a></li>')
        rel.append('<li><a href="../standings/">ترتيب كل البطولات</a></li>')
        rel.append('<li><a href="../articles/">مقالات قوانين كرة القدم</a></li>')
        rel.append('</ul>')
        body.append(''.join(rel))
        open(path, 'w', encoding='utf-8').write(page(
            path, '%s: جدول الترتيب بالنقاط والأهداف | زين أرينا' % name,
            'جدول %s كامل: نقاط كل فريق، الأهداف له وعليه، والفارق والمركز. البيانات من نفس مصدر التطبيق وبتتحدّث بعد كل جولة.' % name,
            ''.join(body), [('matches/', 'مباريات اليوم'), ('standings/', 'ترتيب البطولات'), ('', name)]))
        new_urls.append(path)
        lead = rows[0]
        index_rows.append((name, slug, tname2(lead['name']), lead['pts'], len(rows)))

    # hub
    body = ['<h1>ترتيب البطولات</h1>',
            '<p>جداول ترتيب %s من بيانات التطبيق، محدّثة بعد كل جولة.</p>' % plural(len(index_rows), 'بطولة واحدة', 'بطولتين', 'بطولات', 'بطولة'),
            '<style>%s</style>' % CSS_EXTRA, '<div class="lgrid">']
    for name, slug, leader, pts, n in index_rows:
        body.append('<a href="%s.html"><b>%s</b><br><span class="note">%s فريق · المتصدّر %s بـ%d نقطة</span></a>'
                    % (slug, esc(name), n, esc(leader), pts))
    body.append('</div>')
    body.append('<p><a href="../matches/">مباريات اليوم</a> · <a href="../news/">آخر الأخبار</a> · '
                '<a href="../articles/">قوانين اللعبة</a></p>')
    open('standings/index.html', 'w', encoding='utf-8').write(page(
        'standings/', 'ترتيب البطولات والجداول | ZAIN ARENA',
        'جداول ترتيب كل البطولات العربية والأوروبية بالنقاط والأهداف، محدّثة تلقائيًا. من ZAIN ARENA.',
        ''.join(body), [('matches/', 'مباريات اليوم'), ('standings/', 'ترتيب البطولات')]))
    new_urls.append('standings/')

    # one internal link from each league page back to its table
    for name in cache:
        slug = slugify(name)
        lp = 'leagues/%s.html' % slug
        if not os.path.exists(lp):
            continue
        html_txt = open(lp, encoding='utf-8').read()
        marker = 'standings/%s.html' % slug
        if marker in html_txt:
            continue
        box = ('<div class="box"><p>شوف <a href="../%s">جدول ترتيب %s كامل</a> بالنقاط والأهداف.</p></div>'
               % (marker, esc(name)))
        if '<footer' in html_txt:
            html_txt = html_txt.replace('<footer', box + '<footer', 1)
        else:
            html_txt = html_txt.replace('</main>', box + '</main>', 1)
        open(lp, 'w', encoding='utf-8').write(html_txt)

    # sitemap
    sm_path = 'sitemap.xml'
    if os.path.exists(sm_path):
        import re as _re
        sm = open(sm_path, encoding='utf-8').read()
        have = set(_re.findall(r'<loc>([^<]+)</loc>', sm))
        added = []
        for path in new_urls:
            u = BASE + '/' + path
            if u in have:
                sm = _re.sub(r'(<loc>%s</loc><lastmod>)[^<]*' % _re.escape(u), r'\g<1>' + today, sm)
                continue
            sm = sm.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod>'
                            '<changefreq>daily</changefreq><priority>0.7</priority></url></urlset>' % (u, today))
            have.add(u)
            added.append(u)
        sm = prune_sitemap(sm)
        open(sm_path, 'w', encoding='utf-8').write(sm)
        print('standings pages:', len(new_urls), '| new sitemap urls:', len(added),
              '| sitemap total:', sm.count('<loc>'))
        if added:
            try:
                from build_pages import ping_indexnow
                ping_indexnow(added[:200])
            except Exception as e:
                print('indexnow skipped:', repr(e))

    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('build_standings failed:', repr(e))
        sys.exit(0)
