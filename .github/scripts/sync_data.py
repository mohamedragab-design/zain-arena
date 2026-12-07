import json,urllib.request,datetime,os,time
H='https://2.31.182.159/api/v1'
TZ='Africa/Cairo'
os.environ['TZ']=TZ
time.tzset()
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'zainarena-site-sync'})
    return json.load(urllib.request.urlopen(r,timeout=30))
today=datetime.date.today().isoformat()
tom=(datetime.date.today()+datetime.timedelta(days=1)).isoformat()
TEAMS_AR={'Abha':'أبها','Al Diriyah':'الدرعية','Al Shabab':'الشباب','Al Taawon':'التعاون','Al-Hilal Saudi FC':'الهلال','Fulham':'فولهام','Tottenham':'توتنهام'}
def tar(n): return TEAMS_AR.get(n,n)
def _mins(v):
    try:
        return int(str(v).strip().replace('+',''))
    except Exception:
        return None
def day(dt):
    d=get(f'{H}/client/matches?date={dt}&tz={TZ}')['data']
    keep=lambda ms:[{'league':m['league']['name_ar'],'lg_logo':m['league']['logo_url'],
      'home':tar(m['home_team']['name_ar']),'home_logo':m['home_team']['logo_url'],
      'away':tar(m['away_team']['name_ar']),'away_logo':m['away_team']['logo_url'],
      'time':m['formatted_time'],'status':m['status'],'status_label':m['status_label'],
      'minute':m.get('live_minute'),'hs':m['home_score'],'as':m['away_score']} for m in ms]
    live=keep(d.get('live_matches') or d.get('live') or [])
    up=keep(d.get('upcoming_matches') or d.get('scheduled') or [])
    fin=keep(d.get('finished_matches') or d.get('finished') or [])
    # a 'live' match past 120 minutes is over: move it to finished, never bake impossible minutes
    clean=[]
    for m in live:
        mi=_mins(m.get('minute'))
        if mi is not None and mi>120:
            m['status']='finished'; m['status_label']='\u0627\u0646\u062a\u0647\u062a'; m['minute']=None
            fin.append(m)
        else:
            clean.append(m)
    return {'date':dt,'live':clean,'upcoming':up,'finished':fin}
now=datetime.datetime.utcnow().isoformat()+'Z'
out={'fetched_at':now,'today':day(today),'tomorrow':day(tom)}
json.dump(out,open('data/matches.json','w'),ensure_ascii=False,indent=1)
h=get(f'{H}/client/home?sport=football')['data']
news=[{'title':n['title'],'snippet':(n.get('content') or '')[:220],'time_ago':n.get('time_ago'),
       'image':n.get('cover_url') or n.get('media_url')} for n in h['latest_news'][:12]]
json.dump({'fetched_at':now,'news':news},open('data/news.json','w'),ensure_ascii=False,indent=1)
print('synced', now)

# --- bake static HTML into index.html so first paint needs no JS/fetch ---
import re
def esc(s):
    return (str(s or '')).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
def mrow(m,live):
    lg='<div class="lg">'+esc(m['league'])
    if live: lg+=' <span class="mlive-tag">'+((str(m['minute'])+'\u2032 ') if m['minute'] else '')+'لايف</span>'
    lg+='</div>'
    ht='<div class="mteam home">'+('<img src="%s" alt="" loading="lazy">'%esc(m['home_logo']) if m.get('home_logo') else '')+'<span>'+esc(m['home'])+'</span></div>'
    at='<div class="mteam away"><span>'+esc(m['away'])+'</span>'+('<img src="%s" alt="" loading="lazy">'%esc(m['away_logo']) if m.get('away_logo') else '')+'</div>'
    if m['status']=='finished' or live:
        hs=m['hs'] if m['hs'] is not None else 0
        as_=m['as'] if m['as'] is not None else 0
        small=(str(m['minute'])+'\u2032') if live and m['minute'] else ('لايف' if live else (m['status_label'] or 'انتهت'))
        res='<div class="mres">%s - %s<small>%s</small></div>'%(hs,as_,esc(small))
    else:
        res='<div class="mres">%s<small>%s</small></div>'%(esc(m['time']),esc(m['status_label']))
    return '<div class="mrow">'+lg+'<div class="mteams">'+ht+res+at+'</div></div>'
live_html=''.join(mrow(m,True) for m in out['today']['live'])
today_rows=out['today']['live']+out['today']['upcoming']+out['today']['finished']
mlist=''.join(mrow(m,False) for m in today_rows) or '<p class="mload">مفيش ماتشات في اليوم ده.</p>'
ncards=''
for n in news[:9]:
    img='<img src="%s" alt="" loading="lazy" onerror="this.remove()">'%esc(n['image']) if n.get('image') else ''
    sn=n.get('snippet') or ''
    if len(sn)>140: sn=sn[:140]+'...'
    ncards+='<div class="ncard">'+img+'<h3>'+esc(n['title'])+'</h3>'+('<p>'+esc(sn)+'</p>' if sn else '')+('<span class="ntime">'+esc(n['time_ago'])+'</span>' if n.get('time_ago') else '')+'</div>'
def bake(html,tag,content):
    return re.sub(r'(<!--%s-->).*?(<!--/%s-->)'%(tag,tag), lambda mo: mo.group(1)+content+mo.group(2), html, flags=re.S)
idx=open('index.html').read()
if '<!--MLIST-->' in idx:
    idx=bake(idx,'MLIVE',live_html)
    idx=bake(idx,'MLIST',mlist)
    idx=bake(idx,'NLIST',ncards)
    # add the new SEO hub links to the header nav once (idempotent)
    nav_old = '<a href="articles/" style="color:var(--lime);font-weight:800">\u26bd \u0627\u0644\u0645\u0642\u0627\u0644\u0627\u062a</a>'
    nav_new = ('<a href="matches/" style="color:var(--lime);font-weight:800">\u0645\u0628\u0627\u0631\u064a\u0627\u062a \u0627\u0644\u064a\u0648\u0645</a>'
               '<a href="news/" style="color:var(--lime);font-weight:800">\U0001f4f0 \u0627\u0644\u0623\u062e\u0628\u0627\u0631</a>' + nav_old)
    if nav_old in idx and 'href="matches/"' not in idx:
        idx = idx.replace(nav_old, nav_new, 1)
        print('header nav: added matches/news links')
    open('index.html','w').write(idx)
    print('baked static html into index.html')
else:
    print('bake markers missing in index.html, skipped')
