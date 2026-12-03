import json,urllib.request,datetime,os
H='https://2.31.182.159/api/v1'
TZ='Africa/Cairo'
os.environ['TZ']=TZ
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'zainarena-site-sync'})
    return json.load(urllib.request.urlopen(r,timeout=30))
today=datetime.date.today().isoformat()
tom=(datetime.date.today()+datetime.timedelta(days=1)).isoformat()
def day(dt):
    d=get(f'{H}/client/matches?date={dt}&tz={TZ}')['data']
    keep=lambda ms:[{'league':m['league']['name_ar'],'lg_logo':m['league']['logo_url'],
      'home':m['home_team']['name_ar'],'home_logo':m['home_team']['logo_url'],
      'away':m['away_team']['name_ar'],'away_logo':m['away_team']['logo_url'],
      'time':m['formatted_time'],'status':m['status'],'status_label':m['status_label'],
      'minute':m.get('live_minute'),'hs':m['home_score'],'as':m['away_score']} for m in ms]
    return {'date':dt,'live':keep(d.get('live_matches') or d.get('live') or []),
            'upcoming':keep(d.get('upcoming_matches') or d.get('scheduled') or []),
            'finished':keep(d.get('finished_matches') or d.get('finished') or [])}
now=datetime.datetime.utcnow().isoformat()+'Z'
out={'fetched_at':now,'today':day(today),'tomorrow':day(tom)}
json.dump(out,open('data/matches.json','w'),ensure_ascii=False,indent=1)
h=get(f'{H}/client/home?sport=football')['data']
news=[{'title':n['title'],'snippet':(n.get('content') or '')[:220],'time_ago':n.get('time_ago'),
       'image':n.get('cover_url') or n.get('media_url')} for n in h['latest_news'][:12]]
json.dump({'fetched_at':now,'news':news},open('data/news.json','w'),ensure_ascii=False,indent=1)
print('synced', now)
