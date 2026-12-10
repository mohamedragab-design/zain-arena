(function(){
var PLAY='https://play.google.com/store/apps/details?id=com.zainarena.sports';
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
function mins(m){var s=(m&&m.minute!=null)?String(m.minute):'';return s.replace(/[\s'\u2019\u2032\u02b9]+$/,'')}
function mrow(m,live,stale){
 var r=el('div','mrow');
 var lg=el('div','lg',m.league||'');r.appendChild(lg);
 if(live){var t=el('span','mlive-tag',(stale?'التحديث متأخر':((m.minute?(mins(m)+'\u2032 '):'')+'لايف')));lg.appendChild(document.createTextNode(' '));lg.appendChild(t)}
 var w=el('div','mteams');
 var ht=el('div','mteam home');if(m.home_logo){var i=new Image();i.src=m.home_logo;i.alt='';i.loading='lazy';ht.appendChild(i)}ht.appendChild(el('span',null,m.home));
 var res=el('div','mres');
 if(m.status==='finished'||live){res.appendChild(document.createTextNode((m.hs!=null?m.hs:0)+' - '+(m.as!=null?m.as:0)));res.appendChild(el('small',null,live?(stale?'آخر نتيجة مؤكدة':(m.minute?mins(m)+'\u2032':'لايف')):(m.status_label||'انتهت')))}
 else if(m.status==='live'){res.appendChild(document.createTextNode((m.hs!=null?m.hs:0)+' - '+(m.as!=null?m.as:0)));res.appendChild(el('small',null,stale?'التحديث متأخر':(mins(m)?mins(m)+'\u2032 لايف':'لايف')))}
 else{res.appendChild(document.createTextNode(m.time||''));res.appendChild(el('small',null,m.status_label||''))}
 var at=el('div','mteam away');at.appendChild(el('span',null,m.away));if(m.away_logo){var i2=new Image();i2.src=m.away_logo;i2.alt='';i2.loading='lazy';at.appendChild(i2)}
 w.appendChild(ht);w.appendChild(res);w.appendChild(at);r.appendChild(w);
 return r}
function renderMatches(d){
 var liveBox=document.getElementById('m-live');liveBox.innerHTML='';
 var ts=d.fetched_at?Date.parse(d.fetched_at):NaN;
 var age=isNaN(ts)?9999:(Date.now()-ts)/60000;
 if(!isNaN(ts)){
  var dt2=new Date(ts),p2=function(n){return n<10?'0'+n:''+n};
  var note=el('p','mload','\u0622\u062e\u0631 \u062a\u062d\u062f\u064a\u062b '+p2(dt2.getHours())+':'+p2(dt2.getMinutes())+(age>25?' \u2014 \u0627\u0644\u062a\u062d\u062f\u064a\u062b \u0645\u062a\u0623\u062e\u0631\u060c \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a \u0645\u0645\u0643\u0646 \u062a\u0643\u0648\u0646 \u0642\u062f\u064a\u0645\u0629':''));
  liveBox.appendChild(note);
 }
 (d.today.live||[]).forEach(function(m){
  if(age>180)return;
  liveBox.appendChild(mrow(m,true,age>20))
 });
 var list=document.getElementById('m-list');
 function show(day){
  list.innerHTML='';
  var rows=(d[day].upcoming||[]).concat(d[day].finished||[]);
  if(!rows.length&&!(d[day].live||[]).length){list.appendChild(el('p','mload','مفيش ماتشات في اليوم ده.'));return}
  (d[day].live||[]).concat(rows).forEach(function(m){list.appendChild(mrow(m,false,age>20))})}
 var bt=document.getElementById('mt-t'),bm=document.getElementById('mt-m');
 bt.onclick=function(){bt.className='mon';bm.className='';show('today')};
 bm.onclick=function(){bm.className='mon';bt.className='';show('tomorrow')};
 show('today')}
function renderNews(d){
 var list=document.getElementById('n-list');list.innerHTML='';
 (d.news||[]).slice(0,9).forEach(function(n){
  var c=el('div','ncard');
  if(n.image){var i=new Image();i.src=n.image;i.alt='';i.loading='lazy';i.onerror=function(){i.remove()};c.appendChild(i)}
  c.appendChild(el('h3',null,n.title));
  if(n.snippet)c.appendChild(el('p',null,n.snippet.length>140?n.snippet.slice(0,140)+'...':n.snippet));
  if(n.time_ago)c.appendChild(el('span','ntime',n.time_ago));
  list.appendChild(c)})}
function fallback(id,txt){var b=document.getElementById(id);if(b)b.innerHTML='<p class="mload">'+txt+'</p>'}
function fetchJSON(url,cb,fb){
 var done=false;
 function attempt(n){
  var ctrl=('AbortController' in window)?new AbortController():null;
  var t=setTimeout(function(){if(ctrl)ctrl.abort()},12000);
  fetch(url+(url.indexOf('?')>-1?'&':'?')+'v='+(new Date().getTime()),{cache:'no-store',signal:ctrl?ctrl.signal:undefined})
  .then(function(r){if(!r.ok)throw new Error('http');return r.json()})
  .then(function(d){if(done)return;done=true;clearTimeout(t);try{cb(d)}catch(e){fb()}})
  .catch(function(){clearTimeout(t);if(!done&&n<1){attempt(n+1)}else if(!done){done=true;fb()}})}
 attempt(0)}
function load(){
 if(!('fetch' in window)){fallback('m-list','الماتشات متاحة لايف في التطبيق.');fallback('n-list','الأخبار متاحة في التطبيق.');return}
 fetchJSON('data/matches.json',renderMatches,function(){fallback('m-list','الماتشات متاحة لايف في التطبيق.')});
 fetchJSON('data/news.json',renderNews,function(){fallback('n-list','الأخبار متاحة في التطبيق.')})}
try{load()}catch(e){fallback('m-list','الماتشات متاحة لايف في التطبيق.');fallback('n-list','الأخبار متاحة في التطبيق.')}
setInterval(function(){try{load()}catch(e){}},300000);
})();
