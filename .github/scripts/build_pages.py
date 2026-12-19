#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Programmatic SEO pages for zainarena.site.

Reads data/matches.json (written by sync_data.py every 15 minutes), keeps a
rolling 30-day history in data/history.json, then generates static, crawlable
pages:

  /matches/index.html            today's fixtures (canonical hub)
  /matches/<date>.html           one page per day in the window
  /leagues/<slug>.html           one page per competition
  /teams/<slug>.html             one page per team with enough matches
  /sitemap.xml                   merged with the existing entries

Nothing here invents data: every line comes from the app backend.
Run from the repository root. Safe to re-run: output is deterministic.
"""
import json, os, re, sys, html, datetime, hashlib, unicodedata, time

BASE = 'https://zainarena.site'
TZ = 'Africa/Cairo'
os.environ['TZ'] = TZ
time.tzset()
WINDOW_DAYS = 30

# ---------- sitemap allow-list ----------
# The sitemap is a curated set: home, the section hubs, every article (rules +
# news), every topic landing page (the Arabic search terms) and the eight core
# league pages. Everything else stays live and linked
# from the site, it is just not listed here, so Google stops treating hundreds
# of near-duplicate programmatic pages as crawl targets.
SITEMAP_HUBS = ('articles/', 'news/', 'topics/', 'matches/', 'teams/',
                'leagues/', 'standings/', 'reports/', 'download/')
SITEMAP_LEAGUES = {
    'aldwry-almsry-almmtaz', 'dwry-rwshn-alsawdy', 'aldwry-alanjlyzy-almmtaz',
    'aldwry-alasbany', 'aldwry-alaytaly', 'aldwry-alalmany',
    'aldwry-alfrnsy', 'dwry-abtal-awrwba',
}


def sitemap_keep(url):
    p = url[len(BASE) + 1:] if url.startswith(BASE + '/') else url
    if p in ('', BASE):
        return True
    if p in SITEMAP_HUBS:
        return True
    if p.startswith('articles/') and p.endswith('.html'):
        return True
    if p.startswith('news/') and p.endswith('.html'):
        return True
    if p.startswith('topics/') and p.endswith('.html'):
        return True
    if p.startswith('leagues/') and p.endswith('.html') and p[len('leagues/'):-5] in SITEMAP_LEAGUES:
        return True
    return False


def prune_sitemap(sm):
    def _keep(m):
        return m.group(0) if sitemap_keep(m.group(1)) else ''
    return re.sub(r'<url><loc>([^<]+)</loc>.*?</url>', _keep, sm, flags=re.S)


AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TR = {
    'ا': 'a', 'أ': 'a', 'إ': 'a', 'آ': 'a', 'ب': 'b', 'ت': 't', 'ث': 'th',
    'ج': 'j', 'ح': 'h', 'خ': 'kh', 'د': 'd', 'ذ': 'dh', 'ر': 'r', 'ز': 'z',
    'س': 's', 'ش': 'sh', 'ص': 's', 'ض': 'd', 'ط': 't', 'ظ': 'z', 'ع': 'a',
    'غ': 'gh', 'ف': 'f', 'ق': 'q', 'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n',
    'ه': 'h', 'و': 'w', 'ي': 'y', 'ى': 'a', 'ة': 'a', 'ء': '', 'ئ': 'y',
    'ؤ': 'w', 'ﻻ': 'la', 'ـ': '',
}
AR_MONTH = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
            7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_DAY = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}


def esc(s):
    return html.escape(str('' if s is None else s), quote=True)


def plural(n, one, two, few, many):
    """Arabic counted noun: 1 / 2 / 3-10 / 11+."""
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return '%d %s' % (n, few)
    return '%d %s' % (n, many)


# Arabic display names for the clubs people actually search for. Keys are the
# backend's name_ar values; anything missing keeps the name as it came.
TEAM_AR = {
    'AC Milan': 'ميلان', 'Inter': 'إنتر ميلان', 'Inter Milan': 'إنتر ميلان',
    'Juventus': 'يوفنتوس', 'Napoli': 'نابولي', 'Roma': 'روما', 'Lazio': 'لاتسيو',
    'Fiorentina': 'فيورنتينا', 'Atalanta': 'أتالانتا', 'Bologna': 'بولونيا',
    'Torino': 'تورينو', 'Udinese': 'أودينيزي', 'Genoa': 'جنوى', 'Como': 'كومو',
    'Real Madrid': 'ريال مدريد', 'Barcelona': 'برشلونة', 'Atletico Madrid': 'أتلتيكو مدريد',
    'Sevilla': 'إشبيلية', 'Real Betis': 'ريال بيتيس', 'Valencia': 'فالنسيا',
    'Villarreal': 'فياريال', 'Athletic Club': 'أتلتيك بلباو', 'Athletic Bilbao': 'أتلتيك بلباو',
    'Real Sociedad': 'ريال سوسيداد', 'Celta Vigo': 'سيلتا فيغو', 'Getafe': 'خيتافي',
    'Osasuna': 'أوساسونا', 'Elche': 'إلتشي', 'Rayo Vallecano': 'رايو فايكانو',
    'Espanyol': 'إسبانيول', 'Mallorca': 'مايوركا', 'Girona': 'جيرونا',
    'Alaves': 'ألافيس', 'Levante': 'ليفانتي', 'Malaga': 'مالقا',
    'Deportivo La Coruna': 'ديبورتيفو لاكورونيا', 'Racing Santander': 'راسينج سانتاندير',
    'Manchester City': 'مانشستر سيتي', 'Manchester United': 'مانشستر يونايتد',
    'Liverpool': 'ليفربول', 'Arsenal': 'أرسنال', 'Chelsea': 'تشيلسي',
    'Tottenham': 'توتنهام', 'Newcastle': 'نيوكاسل', 'Aston Villa': 'أستون فيلا',
    'Brighton': 'برايتون', 'West Ham': 'وست هام', 'Everton': 'إيفرتون',
    'Fulham': 'فولهام', 'Crystal Palace': 'كريستال بالاس',
    'Nottingham Forest': 'نوتنغهام فورست', 'Bournemouth': 'بورنموث',
    'Brentford': 'برينتفورد', 'Wolves': 'وولفرهامبتون', 'Wolverhampton': 'وولفرهامبتون',
    'Leeds': 'ليدز', 'Burnley': 'بيرنلي', 'Sunderland': 'سندرلاند',
    'Bayern Munich': 'بايرن ميونخ', 'Borussia Dortmund': 'بوروسيا دورتموند',
    'RB Leipzig': 'لايبزيج', 'Bayer Leverkusen': 'باير ليفركوزن',
    'Eintracht Frankfurt': 'أينتراخت فرانكفورت', 'Stuttgart': 'شتوتغارت',
    'Werder Bremen': 'فيردر بريمن', 'Wolfsburg': 'فولفسبورج', 'Freiburg': 'فرايبورج',
    'Hoffenheim': 'هوفنهايم', 'Union Berlin': 'يونيون برلين', 'Mainz': 'ماينز',
    'Augsburg': 'أوجسبورج', 'Borussia Monchengladbach': 'مونشنغلادباخ',
    'Paris Saint Germain': 'باريس سان جيرمان', 'PSG': 'باريس سان جيرمان',
    'Marseille': 'مارسيليا', 'Lyon': 'ليون', 'Monaco': 'موناكو', 'Lille': 'ليل',
    'Nice': 'نيس', 'Lens': 'لانس', 'Rennes': 'رين',
    'Benfica': 'بنفيكا', 'Porto': 'بورتو', 'Sporting CP': 'سبورتينج لشبونة',
    'Ajax': 'أياكس', 'PSV': 'آيندهوفن', 'Feyenoord': 'فينورد',
    'Galatasaray': 'غلطة سراي', 'Fenerbahce': 'فنربخشة', 'Besiktas': 'بشكتاش',
    'Trabzonspor': 'طرابزون سبور', 'Olympiakos Piraeus': 'أولمبياكوس',
    'Celtic': 'سيلتيك', 'Rangers': 'رينجرز',
    'Al Hilal': 'الهلال', 'Al-Hilal Saudi FC': 'الهلال', 'Al Nassr': 'النصر',
    'Al Ittihad': 'الاتحاد', 'Al Ahli': 'الأهلي', 'Al Shabab': 'الشباب',
    'Al Taawon': 'التعاون', 'Al Ettifaq': 'الاتفاق', 'Al Fateh': 'الفتح',
    'Al Fayha': 'الفيحاء', 'Damac': 'ضمك', 'Abha': 'أبها', 'Al Khaleej': 'الخليج',
    'Al Riyadh': 'الرياض', 'Al Okhdood': 'الأخدود', 'Al Kholood': 'الخلود',
    'Al Raed': 'الرائد', 'Al Wehda': 'الوحدة', 'Al Hazem': 'الحزم',
    'Al Qadsiah': 'القادسية', 'Al Orubah': 'العروبة', 'Al Tai': 'الطائي',
    'Pyramids': 'بيراميدز', 'Pyramids FC': 'بيراميدز', 'Zamalek': 'الزمالك',
    'Al Ahly': 'الأهلي', 'Ismaily': 'الإسماعيلي', 'ENPPI': 'إنبي',
    'Ceramica Cleopatra': 'سيراميكا كليوباترا', 'Al Masry': 'المصري',
    'Future FC': 'فيوتشر', 'Modern Future': 'مودرن فيوتشر', 'Smouha': 'سموحة',
    'El Gouna': 'الجونة', 'Pharco': 'فاركو', 'ZED': 'زد',
    'Talaea El Gaish': 'طلائع الجيش', 'Baladeyet El Mahalla': 'بلدية المحلة',
    'Ghazl El Mahalla': 'غزل المحلة', 'Petrojet': 'بتروجت',
    'Al Mokawloon': 'المقاولون العرب', 'Aswan': 'أسوان',
    'Ittihad Alexandria': 'الاتحاد السكندري', 'Al Ittihad Alexandria': 'الاتحاد السكندري',
    'Parma': 'بارما', 'Cagliari': 'كالياري', 'Sassuolo': 'ساسولو', 'Venezia': 'فينيسيا',
    'Lecce': 'ليتشي', 'Hellas Verona': 'فيرونا', 'Verona': 'فيرونا', 'Empoli': 'إمبولي',
    'Pisa': 'بيزا', 'Cremonese': 'كريمونيزي', 'Monza': 'مونزا', 'Sampdoria': 'سامبدوريا',
    'Palermo': 'باليرمو', 'Salernitana': 'ساليرنيتانا', 'Bari': 'باري', 'Spezia': 'سبيزيا',
    'Las Palmas': 'لاس بالماس', 'Real Valladolid': 'بلد الوليد', 'Valladolid': 'بلد الوليد',
    'Almeria': 'ألميريا', 'Cadiz': 'قادش', 'Leganes': 'ليجانيس', 'Real Oviedo': 'ريال أوفييدو',
    'Real Zaragoza': 'ريال سرقسطة', 'Sporting Gijon': 'سبورتينج خيخون', 'Eibar': 'إيبار',
    'Huesca': 'أويسكا', 'Mirandes': 'ميرانديس', 'Tenerife': 'تينيريفي', 'Albacete': 'ألباسيتي',
    'Kasımpaşa': 'قاسم باشا', 'Göztepe': 'جوزتبه', 'Konyaspor': 'قونية سبور',
    'Antalyaspor': 'أنطاليا سبور', 'Alanyaspor': 'ألانيا سبور', 'Kayserispor': 'قيصري سبور',
    'Sivasspor': 'سيواس سبور', 'Rizespor': 'ريزا سبور', 'Samsunspor': 'سامسون سبور',
    'PAOK': 'باوك', 'AEK Athens': 'أيك أثينا', 'Panathinaikos': 'باناثينايكوس',
    'Club Brugge': 'كلوب بروج', 'Anderlecht': 'أندرلخت', 'AZ Alkmaar': 'أز ألكمار',
    'Twente': 'توينتي', 'Utrecht': 'أوترخت', 'Braga': 'براغا',
    'Vitoria Guimaraes': 'فيتوريا غيماريش', 'Strasbourg': 'ستراسبورج', 'Nantes': 'نانت',
    'Montpellier': 'مونبلييه', 'Toulouse': 'تولوز', 'Brest': 'بريست', 'Reims': 'ريمس',
    'Auxerre': 'أوكسير', 'Angers': 'أنجيه', 'Le Havre': 'لوهافر', 'Saint-Etienne': 'سانت إتيان',
    'Metz': 'ميتز', 'Lorient': 'لوريان', 'Hamburger SV': 'هامبورج', 'St Pauli': 'سان باولي',
    'Heidenheim': 'هايدنهايم', 'Bochum': 'بوخوم', 'Holstein Kiel': 'هولشتاين كيل',
    'Ipswich': 'إبسويتش', 'Sheffield United': 'شيفيلد يونايتد', 'Norwich': 'نوريتش',
    'Watford': 'واتفورد', 'Middlesbrough': 'ميدلسبره', 'West Brom': 'وست بروميتش',
    'Coventry': 'كوفنتري', 'Millwall': 'ميلوول', 'Preston': 'بريستون',
    'QPR': 'كوينز بارك رينجرز', 'Stoke': 'ستوك سيتي', 'Swansea': 'سوانزي',
    'Cardiff': 'كارديف', 'Hull': 'هال سيتي', 'Blackburn': 'بلاكبيرن',
    'Bristol City': 'بريستول سيتي', 'Derby': 'ديربي', 'Portsmouth': 'بورتسموث',
    'Plymouth': 'بليموث', 'Luton': 'لوتون', 'Sheffield Wednesday': 'شيفيلد وينزداي',
}


def tname(n):
    n = str(n or '')
    return TEAM_AR.get(n, n)

STALE_MIN = 120     # a live match cannot be past 120' and still be live
STALE_HOURS = 4     # nor still 'live' more than 4h after kickoff


def _mins(v):
    # feed sends Arabic-Indic digits with a prime, e.g. "88'" in Arabic-Indic; keep the base minute only.
    base = str(v or '').split('+')[0]
    digits = ''.join(ch for ch in base if ch.isdigit())
    try:
        return int(digits) if digits else None
    except Exception:
        return None


def _kickoff(dt, t):
    try:
        return datetime.datetime.strptime('%s %s' % (dt, str(t).strip()), '%Y-%m-%d %I:%M %p')
    except Exception:
        return None


def mark_stale(rows, dt):
    # A live match the backend stopped updating is NOT finished.
    # Freeze the minute counter and label the result unconfirmed; 'انتهت' comes only from the backend's finished list.
    now = datetime.datetime.now()
    for m in rows:
        if m.get('status') != 'live':
            continue
        mi = _mins(m.get('minute'))
        ko = _kickoff(dt, m.get('time'))
        late = (ko is not None and (now - ko) > datetime.timedelta(hours=STALE_HOURS))
        if (mi is not None and mi > STALE_MIN) or late:
            m['stale'] = True
            m['minute'] = None
            m['status_label'] = '\u0627\u0644\u062a\u062d\u062f\u064a\u062b \u0645\u062a\u0623\u062e\u0631'
        else:
            m['stale'] = False
    return rows


def slugify(name):
    s = str(name or '').strip()
    if not s:
        return 'x'
    out = []
    for ch in s:
        if ch in TR:
            out.append(TR[ch])
        elif ch.isascii() and (ch.isalnum() or ch in '- '):
            out.append(ch)
        elif ch in '·.&/':
            out.append('-')
    slug = re.sub(r'[^a-z0-9]+', '-', ''.join(out).lower()).strip('-')
    if not slug:
        slug = 'x' + hashlib.sha1(s.encode('utf-8')).hexdigest()[:6]
    return slug[:60]


def human_date(iso):
    d = datetime.date.fromisoformat(iso)
    return '%s %d %s %d' % (AR_DAY[d.weekday()], d.day, AR_MONTH[d.month], d.year)


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return '%d %s' % (d.day, AR_MONTH[d.month])


CSS = """
body{margin:0;background:#0b1020;color:#e8ecf5;font:18px/1.9 'Segoe UI',Tahoma,Arial,sans-serif}
main{max-width:860px;margin:0 auto;padding:26px 18px 110px}
a{color:#c6ff3d;text-decoration:none}a:hover{text-decoration:underline}
h1{font-size:clamp(24px,4vw,34px);line-height:1.5;margin:.4em 0}
h2{font-size:clamp(19px,3vw,24px);margin:1.6em 0 .5em;color:#fff}
.crumb{font-size:14px;opacity:.75}.crumb a{color:#9fb0cc}
.mrow{border:1px solid rgba(255,255,255,.12);border-radius:14px;padding:10px 14px;margin:10px 0;background:rgba(255,255,255,.03)}
.lg{font-size:13px;opacity:.7;margin-bottom:6px}
.mteams{display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:nowrap}
.mteam{display:flex;align-items:center;gap:8px;font-weight:600;min-width:0}
.mteam span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mteam img{width:22px;height:22px;object-fit:contain}
.mteam.away{justify-content:flex-end}
.mres{font-weight:800;color:#c6ff3d;white-space:nowrap;text-align:center;min-width:92px}
.mres small{display:block;font-size:11px;font-weight:500;color:#9fb0cc}
.cta{display:inline-block;background:#c6ff3d;color:#0b1020;font-weight:800;padding:11px 20px;border-radius:12px;margin:14px 0}
.box{border-right:4px solid #c6ff3d;background:rgba(198,255,61,.08);padding:10px 14px;border-radius:10px;margin:16px 0}
ul.rel{padding-inline-start:18px}
.dlbar{position:fixed;bottom:0;left:0;right:0;background:#141c33;border-top:1px solid rgba(255,255,255,.12);display:flex;justify-content:center;align-items:center;gap:14px;padding:10px;font-size:14px}
.dlbar a{background:#c6ff3d;color:#0b1020;font-weight:800;padding:8px 14px;border-radius:10px}
.days{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.days a{border:1px solid rgba(255,255,255,.15);border-radius:10px;padding:6px 10px;font-size:14px;color:#e8ecf5}
.days a.on{background:#c6ff3d;color:#0b1020;font-weight:800;border-color:#c6ff3d}
footer{opacity:.6;font-size:13px;margin-top:40px}
"""

APP = 'https://play.google.com/store/apps/details?id=com.zainarena.sports'


NAV_HTML = ("<p class='snav'><a href='%s/'>الرئيسية</a> · <a href='%s/matches/'>مباريات اليوم</a> · "
            "<a href='%s/teams/'>الفرق</a> · <a href='%s/leagues/'>البطولات</a> · "
            "<a href='%s/articles/'>قوانين اللعبة</a> · <a href='%s/download/'>تحميل التطبيق</a></p>") % ((BASE,) * 6)


def page(slug_path, title, desc, body, crumbs, jsonld_extra=None, canonical=None):
    url = canonical or (BASE + '/' + slug_path)
    crumb_html = ' · '.join('<a href="%s">%s</a>' % (esc(h if h.startswith('http') else BASE + '/' + h), esc(t)) for h, t in crumbs)
    ld = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': title.split(' | ')[0],
        'url': url,
        'inLanguage': 'ar',
        'isPartOf': {'@type': 'WebSite', 'name': 'ZAIN ARENA', 'url': BASE + '/'},
    }
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': t, 'item': (BASE + '/' + h) if h else BASE + '/'}
        for i, (h, t) in enumerate([('', 'الرئيسية')] + crumbs)]}
    blocks = [ld, bc] + (jsonld_extra or [])
    ldhtml = ''.join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False) for b in blocks)
    return """<!doctype html><html lang='ar' dir='rtl'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>%s</title>
<meta name='description' content='%s'>
<link rel='canonical' href='%s'>
<meta property='og:title' content='%s'><meta property='og:description' content='%s'>
<meta property='og:url' content='%s'><meta property='og:image' content='%s/og.jpg'>
<meta name='twitter:card' content='summary_large_image'><meta name='twitter:title' content='%s'>
<meta name='twitter:description' content='%s'>
%s
<style>%s</style></head><body><main>
<p class='crumb'>%s</p>
%s
%s
<div class='dlbar'><span>مواعيد ونتايج الماتشات</span><a href='%s/download/'>حمّل التطبيق مجانًا</a></div>
</main></body></html>
""" % (esc(title), esc(desc), esc(url), esc(title.split(' | ')[0]), esc(desc), esc(url), BASE,
       esc(title.split(' | ')[0]), esc(desc), ldhtml, CSS, crumb_html, NAV_HTML, body, BASE)


TEAM_LINKS = {}


def tlink(name):
    """Team name as a link to its own page when one exists, plain text otherwise."""
    disp = esc(tname(name))
    s = TEAM_LINKS.get(name)
    if not s:
        return disp
    return '<a href="%s/teams/%s.html">%s</a>' % (BASE, s, disp)


def mrow(m, show_league=True):
    lg = ('<div class="lg">%s</div>' % esc(m.get('league', ''))) if show_league else ''
    hl = '<img src="%s" alt="" loading="lazy">' % esc(m['home_logo']) if m.get('home_logo') else ''
    al = '<img src="%s" alt="" loading="lazy">' % esc(m['away_logo']) if m.get('away_logo') else ''
    ht = '<div class="mteam home">%s<span>%s</span></div>' % (hl, tlink(m.get('home', '')))
    at = '<div class="mteam away"><span>%s</span>%s</div>' % (tlink(m.get('away', '')), al)
    st = m.get('status')
    if st == 'finished':
        hs = m.get('hs') if m.get('hs') is not None else 0
        as_ = m.get('as') if m.get('as') is not None else 0
        res = '<div class="mres">%s - %s<small>%s</small></div>' % (hs, as_, esc('انتهت'))
    else:
        # a match still being played shows only its kickoff time: no live score, no live claim
        label = '' if st == 'live' else m.get('status_label', '')
        res = '<div class="mres">%s<small>%s</small></div>' % (esc(m.get('time', '')), esc(label))
    return '<div class="mrow">%s<div class="mteams">%s%s%s</div></div>' % (lg, ht, res, at)


def group_by_league(ms):
    out = {}
    for m in ms:
        out.setdefault(m.get('league') or 'مباريات', []).append(m)
    return out


BACKEND = 'https://2.31.182.159/api/v1'


def fetch_day(dt):
    """Pull one day of fixtures from the app backend (same source sync_data.py uses)."""
    import urllib.request, ssl
    url = '%s/client/matches?date=%s&tz=%s' % (BACKEND, dt, TZ)
    req = urllib.request.Request(url, headers={'User-Agent': 'zainarena-site-build'})
    try:
        raw = urllib.request.urlopen(req, timeout=30).read()
    except Exception:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        raw = urllib.request.urlopen(req, timeout=30, context=ctx).read()
    d = json.loads(raw.decode('utf-8'))['data']
    ms = (d.get('live_matches') or d.get('live') or []) + \
         (d.get('upcoming_matches') or d.get('scheduled') or []) + \
         (d.get('finished_matches') or d.get('finished') or [])
    out = []
    for m in ms:
        out.append({
            'league': m['league']['name_ar'], 'home': m['home_team']['name_ar'],
            'away': m['away_team']['name_ar'], 'time': m.get('formatted_time'),
            'status': m.get('status'), 'status_label': m.get('status_label'),
            'minute': m.get('live_minute'), 'hs': m.get('home_score'), 'as': m.get('away_score'),
            'home_logo': m['home_team'].get('logo_url'), 'away_logo': m['away_team'].get('logo_url'),
        })
    return mark_stale(out, dt)


def load_history():
    p = 'data/history.json'
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding='utf-8'))
        except Exception:
            return {'dates': {}}
    return {'dates': {}}


def slim(m):
    return {k: m.get(k) for k in ('league', 'home', 'away', 'time', 'status', 'status_label', 'minute', 'hs', 'as', 'home_logo', 'away_logo')}


def ping_indexnow(urls):
    """Tell search engines about pages that just appeared. Best effort."""
    import urllib.request
    try:
        key = ''
        for f in os.listdir('.'):
            if re.fullmatch(r'[0-9a-f]{32}\.txt', f):
                key = f[:-4]
                break
        if not key:
            print('indexnow: no key file, skipped')
            return
        body = json.dumps({'host': 'zainarena.site', 'key': key,
                           'keyLocation': '%s/%s.txt' % (BASE, key),
                           'urlList': list(urls)}).encode('utf-8')
        req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body,
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        print('indexnow:', urllib.request.urlopen(req, timeout=30).status, len(urls), 'urls')
    except Exception as e:
        print('indexnow skipped:', repr(e))


def main():
    today = datetime.date.today().isoformat()
    data = json.load(open('data/matches.json', encoding='utf-8'))
    hist = load_history()
    dates = hist.setdefault('dates', {})
    for key in ('today', 'tomorrow'):
        d = data.get(key) or {}
        if not d.get('date'):
            continue
        ms = (d.get('live') or []) + (d.get('upcoming') or []) + (d.get('finished') or [])
        if ms:
            dates[d['date']] = [slim(m) for m in ms]
    # bootstrap: a new checkout has no history, so pull the last two weeks once
    if len([d for d in dates if dates[d]]) < 7:
        for back in range(1, 15):
            iso = (datetime.date.today() - datetime.timedelta(days=back)).isoformat()
            if dates.get(iso):
                continue
            try:
                got = fetch_day(iso)
            except Exception as e:
                print('bootstrap skip', iso, repr(e))
                continue
            if got:
                dates[iso] = got
    # prune old dates
    cutoff = (datetime.date.today() - datetime.timedelta(days=WINDOW_DAYS)).isoformat()
    for k in list(dates):
        if k < cutoff:
            del dates[k]
    json.dump({'updated_at': datetime.datetime.utcnow().isoformat() + 'Z', 'dates': dates},
              open('data/history.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    os.makedirs('matches', exist_ok=True)
    os.makedirs('leagues', exist_ok=True)
    os.makedirs('teams', exist_ok=True)
    all_dates = sorted(dates)

    # ---- slug pre-pass: team links must resolve before any page renders ----
    global TEAM_LINKS
    _leagues, _teams = {}, {}
    for iso in all_dates:
        for m in dates[iso]:
            lg = m.get('league') or ''
            if lg:
                _leagues.setdefault(lg, []).append((iso, m))
            for side in ('home', 'away'):
                nm = m.get(side) or ''
                if nm:
                    _teams.setdefault(nm, []).append((iso, m, side))
    _team_slugs = {}
    for name in _teams:
        base_s = slugify(name)
        s2 = base_s
        n2 = 2
        while s2 in _team_slugs.values():
            s2 = '%s-%d' % (base_s, n2)
            n2 += 1
        _team_slugs[name] = s2
    TEAM_LINKS = {n: _team_slugs[n] for n, rows in _teams.items() if len(rows) >= 3}

    new_urls = []          # (path, lastmod, priority)
    written = 0

    # ---------- day pages ----------
    for iso in all_dates:
        ms = dates[iso]
        if not ms:
            continue
        groups = group_by_league(ms)
        body = ["<h1>مباريات %s</h1>" % esc(human_date(iso))]
        body.append("<p>%s في %s، المواعيد بتوقيت القاهرة.</p>" % (
            plural(len(ms), 'مباراة واحدة', 'مباراتين', 'مباريات', 'مباراة'),
            plural(len(groups), 'بطولة واحدة', 'بطولتين', 'بطولات', 'بطولة')))
        body.append('<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP)
        for lg_name, lms in groups.items():
            body.append('<h2>%s</h2>' % esc(lg_name))
            body.extend(mrow(m, False) for m in lms)
        # day navigation
        idx = all_dates.index(iso)
        nav = ['<div class="days">']
        for j in range(max(0, idx - 4), min(len(all_dates), idx + 5)):
            d2 = all_dates[j]
            href = 'index.html' if d2 == today else '%s.html' % d2
            cls = ' class="on"' if d2 == iso else ''
            nav.append('<a href="%s"%s>%s</a>' % (href, cls, esc(short_date(d2))))
        nav.append('</div>')
        body.append(''.join(nav))
        if iso == today:
            body.append('<p>كل ماتشات اليوم ومواعيدها على <a href="../">الصفحة الرئيسية</a>، والنتايج بتظهر بعد نهاية كل ماتش. وتلاقي '
                        'شروحات <a href="../articles/">قوانين اللعبة</a> كمان.</p>')
        path = 'matches/%s.html' % iso
        open(path, 'w', encoding='utf-8').write(page(
            path, 'مباريات %s والنتايج | ZAIN ARENA' % human_date(iso),
            'جدول مباريات %s في كل البطولات ونتايجها، بمواعيد بتوقيت القاهرة. من ZAIN ARENA.' % human_date(iso),
            ''.join(body), [('matches/', 'مباريات اليوم')],
            canonical=(BASE + '/matches/') if iso == today else None))
        written += 1
        if iso != today:  # today's page is the hub itself, no duplicate in the sitemap
            new_urls.append((path, iso, '0.8'))

    # ---------- today hub ----------
    tms = dates.get(today) or []
    if tms:
        groups = group_by_league(tms)
        body = ['<h1>مباريات اليوم %s</h1>' % esc(human_date(today)),
                '<p>%s اليوم في %s. المواعيد بتوقيت القاهرة، والنتايج بتظهر بعد نهاية كل ماتش.</p>' % (
                    plural(len(tms), 'مباراة واحدة', 'مباراتين', 'مباريات', 'مباراة'),
                    plural(len(groups), 'بطولة واحدة', 'بطولتين', 'بطولات', 'بطولة')),
                '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP]
        for lg_name, lms in groups.items():
            body.append('<h2>%s</h2>' % esc(lg_name))
            body.extend(mrow(m, False) for m in lms)
        tm = (datetime.date.fromisoformat(today) + datetime.timedelta(days=1)).isoformat()
        tms2 = dates.get(tm) or []
        if tms2:
            g2 = group_by_league(tms2)
            body.append('<h2>مباريات بكرة %s</h2>' % esc(human_date(tm)))
            body.append('<p>%s بكرة في %s، المواعيد بتوقيت القاهرة.</p>' % (
                plural(len(tms2), 'مباراة واحدة', 'مباراتين', 'مباريات', 'مباراة'),
                plural(len(g2), 'بطولة واحدة', 'بطولتين', 'بطولات', 'بطولة')))
            for lg_name, lms in g2.items():
                body.append('<h3>%s</h3>' % esc(lg_name))
                body.extend(mrow(m, False) for m in lms)
        past_days = [d for d in all_dates if d < today][-4:]
        if past_days:
            body.append('<h2>نتايج أيام فاتت</h2><ul class="rel">')
            for iso in reversed(past_days):
                body.append('<li><a href="%s.html">مباريات ونتايج %s</a></li>' % (iso, esc(human_date(iso))))
            body.append('</ul>')
        body.append('<p>محتاج تعرف قانون؟ اقرأ <a href="../articles/">مقالات قوانين كرة القدم</a>، '
                    'وتابع <a href="../topics/">صفحات المواضيع</a> زي نتايج المباريات ومواعيدها.</p>')
        open('matches/index.html', 'w', encoding='utf-8').write(page(
            'matches/', 'مباريات اليوم وبكرة %s: المواعيد والنتايج | ZAIN ARENA' % short_date(today),
            'مواعيد مباريات اليوم وبكرة %s في البطولات العربية والأوروبية بتوقيت القاهرة، ونتايج الماتشات بعد نهايتها. من ZAIN ARENA.' % short_date(today),
            ''.join(body), [('matches/', 'مباريات اليوم')]))
        written += 1
        new_urls.append(('matches/', today, '0.9'))

    # ---------- league + team pages ----------
    leagues, teams = {}, {}
    for iso in all_dates:
        for m in dates[iso]:
            lg = m.get('league') or ''
            if lg:
                leagues.setdefault(lg, []).append((iso, m))
            for side in ('home', 'away'):
                nm = m.get(side) or ''
                if nm:
                    teams.setdefault(nm, []).append((iso, m, side))

    lg_slugs, team_slugs = {}, {}
    for name in leagues:
        s = slugify(name)
        while s in lg_slugs.values():
            s += '-2'
        lg_slugs[name] = s
    for name in teams:
        s = slugify(name)
        base_s = s
        n = 2
        while s in team_slugs.values():
            s = '%s-%d' % (base_s, n)
            n += 1
        team_slugs[name] = s

    for name, rows in leagues.items():
        rows.sort(key=lambda r: r[0])
        path = 'leagues/%s.html' % lg_slugs[name]
        recent = rows[-40:]
        fin = [r for r in rows if r[1].get('status') == 'finished']
        goals = sum((r[1].get('hs') or 0) + (r[1].get('as') or 0) for r in fin)
        body = ['<h1>مباريات %s ونتايجها</h1>' % esc(name),
                '<p>%d مباراة مسجّلة في %s خلال آخر %d يوم، منها %d مباراة منتهية سجّلت %d هدف. الصفحة بتتحدّث تلقائيًا مع كل جدول جديد.</p>'
                % (len(rows), esc(name), WINDOW_DAYS, len(fin), goals),
                '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP]
        cur = None
        for iso, m in reversed(recent):
            if iso != cur:
                body.append('<h2>%s</h2>' % esc(human_date(iso)))
                cur = iso
            body.append(mrow(m, False))
        body.append('<p><a href="../matches/">كل مباريات اليوم</a> · <a href="../articles/">قوانين اللعبة</a></p>')
        open(path, 'w', encoding='utf-8').write(page(
            path, '%s: مباريات ونتايج | ZAIN ARENA' % name,
            'جدول مباريات %s ونتايجها الأخيرة بمواعيد بتوقيت القاهرة. تحديث تلقائي من ZAIN ARENA.' % name,
            ''.join(body), [('matches/', 'مباريات اليوم'), ('leagues/', name)]))
        written += 1
        new_urls.append((path, recent[-1][0], '0.6'))

    for name, rows in teams.items():
        if len(rows) < 3:
            continue  # not enough substance for its own page
        rows.sort(key=lambda r: r[0])
        disp = tname(name)
        path = 'teams/%s.html' % team_slugs[name]
        lg = rows[-1][1].get('league') or ''
        played = [r for r in rows if r[1].get('status') == 'finished']
        upcoming = [r for r in rows if r[1].get('status') != 'finished']
        w = d = l = gf = ga = 0
        for iso, m, side in played:
            hs, as_ = m.get('hs'), m.get('as')
            if hs is None or as_ is None:
                continue
            mine, theirs = (hs, as_) if side == 'home' else (as_, hs)
            gf += mine; ga += theirs
            if mine > theirs: w += 1
            elif mine < theirs: l += 1
            else: d += 1
        body = ['<h1>مباريات %s: الجدول والنتايج</h1>' % esc(disp),
                '<p>كل ماتشات %s المسجّلة على ZAIN ARENA%s، بمواعيد بتوقيت القاهرة ونتايج نهائية.</p>'
                % (esc(disp), (' في %s' % esc(lg)) if lg else ''),
                '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP]
        if upcoming:
            body.append('<h2>الماتشات الجاية</h2>')
            for iso, m, _ in upcoming[-6:]:
                body.append('<p>%s: %s</p>' % (esc(human_date(iso)), mrow(m)))
        if played:
            body.append('<h2>آخر النتايج</h2>')
            for iso, m, _ in reversed(played[-10:]):
                body.append('<p>%s: %s</p>' % (esc(human_date(iso)), mrow(m)))
        if w + d + l:
            body.append('<div class="box"><p>حصيلة %s في الماتشات المسجّلة: %d فوز، %d تعادل، %d خسارة، سجّل %d هدف واستقبل %d.</p></div>'
                        % (esc(disp), w, d, l, gf, ga))
        if lg and lg in lg_slugs:
            body.append('<p>شوف كمان <a href="../leagues/%s.html">مباريات %s</a> و<a href="../matches/">مباريات اليوم</a>.</p>'
                        % (lg_slugs[lg], esc(lg)))
        open(path, 'w', encoding='utf-8').write(page(
            path, '%s: مباريات اليوم والنتايج | ZAIN ARENA' % disp,
            'جدول مباريات %s القادمة ونتايجها الأخيرة بمواعيد بتوقيت القاهرة. من ZAIN ARENA.' % disp,
            ''.join(body), [('matches/', 'مباريات اليوم'), ('teams/', disp)]))
        written += 1
        new_urls.append((path, rows[-1][0], '0.5'))

    # ---------- hub pages (/leagues/ and /teams/ indexes) ----------
    lg_names = sorted(leagues, key=lambda n: (-len(leagues[n]), n))
    body = ['<h1>كل البطولات والدوريات على زين أرينا</h1>',
            '<p>%s في %d بطولة، كل واحدة بصفحة فيها الماتشات والنتايج ومواعيدها بتوقيت القاهرة.</p>'
            % (plural(sum(len(v) for v in leagues.values()), 'مباراة واحدة', 'مباراتين', 'مباريات', 'مباراة'), len(leagues)),
            '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP,
            '<ul class="rel">']
    for n in lg_names:
        body.append('<li><a href="../leagues/%s.html">%s</a> — %d مباراة</li>' % (lg_slugs[n], esc(n), len(leagues[n])))
    body.append('</ul>')
    body.append('<p><a href="../matches/">مباريات اليوم</a> · <a href="../teams/">كل الفرق</a> · <a href="../articles/">قوانين اللعبة</a></p>')
    open('leagues/index.html', 'w', encoding='utf-8').write(page(
        'leagues/', 'كل البطولات والدوريات: مباريات ونتايج | ZAIN ARENA',
        'قائمة كل البطولات والدوريات على ZAIN ARENA مع عدد المباريات المسجّلة في كل بطولة وروابط صفحتها.',
        ''.join(body), [('matches/', 'مباريات اليوم'), ('leagues/', 'كل البطولات')]))
    written += 1
    new_urls.append(('leagues/', today, '0.7'))

    tm_names = sorted([n for n in teams if len(teams[n]) >= 3], key=lambda n: tname(n))
    body = ['<h1>كل الفرق على زين أرينا</h1>',
            '<p>%d فريق، كل فريق بصفحة فيها ماتشاته الجاية وآخر نتايجه وحصيلته.</p>' % len(tm_names),
            '<a class="cta" href="%s" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>' % APP,
            '<ul class="rel">']
    for n in tm_names:
        body.append('<li><a href="../teams/%s.html">%s</a></li>' % (team_slugs[n], esc(tname(n))))
    body.append('</ul>')
    body.append('<p><a href="../matches/">مباريات اليوم</a> · <a href="../leagues/">كل البطولات</a></p>')
    open('teams/index.html', 'w', encoding='utf-8').write(page(
        'teams/', 'كل الفرق: مباريات ونتايج كل فريق | ZAIN ARENA',
        'قائمة كل الفرق على ZAIN ARENA مع رابط صفحة كل فريق: الماتشات الجاية وآخر النتايج والحصيلة.',
        ''.join(body), [('matches/', 'مباريات اليوم'), ('teams/', 'كل الفرق')]))
    written += 1
    new_urls.append(('teams/', today, '0.7'))

    # ---------- sitemap merge ----------
    sm_path = 'sitemap.xml'
    sm = open(sm_path, encoding='utf-8').read()
    have = set(re.findall(r'<loc>([^<]+)</loc>', sm))
    added = []
    for path, lastmod, pri in new_urls:
        u = BASE + '/' + path
        if u in have:
            # refresh lastmod for day pages so Google sees the update
            sm = re.sub(r'(<loc>%s</loc><lastmod>)[^<]*' % re.escape(u), r'\g<1>' + lastmod, sm)
            continue
        sm = sm.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>%s</priority></url></urlset>' % (u, lastmod, pri))
        have.add(u)
        added.append(u)
    sm = prune_sitemap(sm)
    open(sm_path, 'w', encoding='utf-8').write(sm)
    print('pages written:', written, '| urls in sitemap:', sm.count('<loc>'), '| new urls:', len(added))
    if added:
        added = [u for u in added if sitemap_keep(u)]
        open('/tmp/indexnow_urls.json', 'w', encoding='utf-8').write(json.dumps(added[:200], ensure_ascii=False))
        if added:
            ping_indexnow(added[:200])


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('build_pages failed:', repr(e))
        sys.exit(0)
