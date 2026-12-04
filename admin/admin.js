/* ZAIN ARENA control panel (PWA) — edits content.json in the repo via GitHub Contents API */
var REPO='mohamedragab-design/zain-arena';
var API='https://api.github.com/repos/'+REPO+'/contents/';
var TOK='',C=null,SHA='',TAB='news';

function $(i){return document.getElementById(i)}
function msg(t,k){var m=$('msg');m.textContent=t;m.className=k||'ok';clearTimeout(m._t);if(k!=='err')m._t=setTimeout(function(){m.className=''},5000)}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function hdr(){return {'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github+json'}}
function b64(s){return btoa(unescape(encodeURIComponent(s)))}
function fmtTs(ts){if(ts==null||ts==='')return'';var d=new Date(isNaN(Number(ts))?ts:Number(ts));if(isNaN(d))return'';try{return d.toLocaleDateString('ar-EG',{day:'numeric',month:'long',year:'numeric'})+' - '+d.toLocaleTimeString('ar-EG',{hour:'numeric',minute:'2-digit'})}catch(e){return d.toISOString().slice(0,10)}}
function sha256(s){return crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)).then(function(b){return Array.from(new Uint8Array(b)).map(function(x){return x.toString(16).padStart(2,'0')}).join('')})}

/* ---------- load / save ---------- */
function load(){return fetch(API+'content.json?ref=main&t='+Date.now(),{headers:hdr()}).then(function(r){
  if(!r.ok)throw new Error(r.status===401||r.status===403?'التوكن مش صالح أو مالوش صلاحية':'مش قادر أقرأ الملف ('+r.status+')');
  return r.json()}).then(function(j){SHA=j.sha;C=JSON.parse(decodeURIComponent(escape(atob(j.content.replace(/\n/g,'')))));
  C.news=C.news||[];C.banners=C.banners||[];C.texts=C.texts||{};C.stats=C.stats||{};C.push=C.push||{};C.videos=C.videos||[];C.plans=C.plans||[];C.faq=C.faq||[];C.links=C.links||{app:[],me:[]};C.links.app=C.links.app||[];C.links.me=C.links.me||[];});}
function start(){msg('جاري التحميل...');load().then(function(){$('login').classList.add('hide');$('app').classList.remove('hide');msg('');render()}).catch(function(e){msg(e.message,'err')})}
$('save').onclick=function(){msg('جاري الحفظ...');
  fetch(API+'content.json',{method:'PUT',headers:hdr(),body:JSON.stringify({message:'admin: update content',content:b64(JSON.stringify(C,null,1)),sha:SHA,branch:'main'})}).then(function(r){
    if(!r.ok)throw new Error('فشل الحفظ ('+r.status+')'+(r.status===404?' - التوكن محتاج صلاحية Contents: Read and write':''));
    return r.json()}).then(function(j){SHA=j.content.sha;msg('اتحفظ ✅ هيظهر على الموقع بعد دقيقة-دقيقتين.');notifyPush()}).catch(function(e){msg(e.message,'err')});};
/* بعد الحفظ: لو فيه خبر جديد اتضاف، ابعت إشعار push لكل المشتركين (بيشتغل أول ما دالة الإرسال تتنصب على Supabase) */
function notifyPush(){try{
  if(!(C.push&&C.push.send_endpoint))return;
  if(!C.news.length)return;
  var latest=C.news[0];if(!latest.ts)return;
  if(localStorage.getItem('za_last_push')===latest.ts)return;
  localStorage.setItem('za_last_push',latest.ts);
  fetch(C.push.send_endpoint,{method:'POST',headers:{'Content-Type':'application/json','x-za-secret':C.push.send_secret||''},body:JSON.stringify({title:'ZAIN ARENA ⚽',body:latest.title,url:'https://zainarena.site/#news',tag:'za-news-'+latest.ts})}).catch(function(){});
}catch(e){}}

/* ---------- login (local gate + GitHub token) ---------- */
function initLogin(){
  var has=localStorage.getItem('za_hash');
  if(has){$('login-fields').classList.remove('hide');$('login-sub').textContent='سجل دخولك عشان تعدل على الموقع';
    if(!(localStorage.getItem('za_tok')||sessionStorage.getItem('za_tok')))$('li-tok').classList.remove('hide');}
  else{$('setup-fields').classList.remove('hide');$('login-sub').textContent='أول مرة؟ اعمل حساب الدخول بتاعك';}
  var tok=localStorage.getItem('za_tok')||sessionStorage.getItem('za_tok');
  if(tok&&has){TOK=tok;start();}
}
$('su-go').onclick=function(){
  var u=$('su-user').value.trim(),p=$('su-pass').value,p2=$('su-pass2').value,t=$('su-tok').value.trim();
  if(!u||!p)return msg('اكتب اسم المستخدم والباسورد','err');
  if(p!==p2)return msg('الباسورد مش مطابق للتأكيد','err');
  if(!t)return msg('اكتب توكن جيت هوب','err');
  sha256(u+':'+p).then(function(h){
    localStorage.setItem('za_hash',h);localStorage.setItem('za_user',u);localStorage.setItem('za_tok',t);TOK=t;start();});};
$('li-go').onclick=function(){
  var u=$('li-user').value.trim(),p=$('li-pass').value,t=$('li-tok').value.trim();
  sha256(u+':'+p).then(function(h){
    if(h!==localStorage.getItem('za_hash'))return msg('بيانات الدخول غلط','err');
    if(t){localStorage.setItem('za_tok',t);}
    TOK=localStorage.getItem('za_tok')||sessionStorage.getItem('za_tok')||'';
    if(!TOK)return msg('اكتب توكن جيت هوب','err');
    start();});};
$('out').onclick=function(){sessionStorage.removeItem('za_tok');location.reload()};

/* ---------- form helpers ---------- */
function inp(path,val,ph,ta,type){return (ta?'<textarea':'<input'+(type?' type="'+type+'"':''))+' data-p="'+path+'" placeholder="'+(ph||'')+'"'+(ta?'>'+esc(val)+'</textarea>':' value="'+esc(val==null?'':val)+'">')}
function sel(path,val,opts){var h='<select data-p="'+path+'">';opts.forEach(function(o){h+='<option value="'+esc(o.v)+'"'+(o.v===val?' selected':'')+'>'+esc(o.t)+'</option>'});return h+'</select>'}
function setp(path,val){var k=path.split('.'),o=C;for(var i=0;i<k.length-1;i++)o=o[k[i]];var last=k[k.length-1];if(last==='features')val=val.split('\n').filter(Boolean);o[last]=val}
function swap(a,i,j){if(j<0||j>=a.length)return;var t=a[i];a[i]=a[j];a[j]=t}

/* ---------- tabs ---------- */
document.querySelectorAll('.bottomnav [data-t]').forEach(function(b){b.onclick=function(){TAB=b.dataset.t;document.querySelectorAll('.bottomnav [data-t]').forEach(function(x){x.classList.toggle('on',x===b)});render();window.scrollTo(0,0)}});

var CATS=[{v:'كورة',t:'كورة ⚽'},{v:'مصارعة',t:'مصارعة 🤼'},{v:'رياضات تانية',t:'رياضات تانية 🏀'},{v:'عام',t:'عام 📰'}];
var PLACES=[{v:'top',t:'فوق (تحت الشريط)'},{v:'mid',t:'النص (بعد الأخبار)'},{v:'bottom',t:'تحت (قبل الفوتر)'}];

function render(){var h='';
 if(TAB==='news'){
  h+='<div class="card"><b>➕ خبر جديد</b><input id="ntitle" placeholder="عنوان الخبر"><textarea id="nbody" placeholder="نص الخبر"></textarea>'+
   '<input id="nimg" placeholder="لينك صورة (اختياري)"><input id="nfile" type="file" accept="image/*">'+
   '<input id="nsrc" placeholder="لينك المصدر (اختياري)"><select id="ncat">'+CATS.map(function(o){return '<option value="'+o.v+'">'+o.t+'</option>'}).join('')+'</select>'+
   '<button id="nadd" class="primary">إضافة الخبر</button><small class="muted">الأخبار اللي هنا بتغطي على الأخبار الأوتوماتيك في الموقع. امسحها كلها لو عايز ترجع الأوتوماتيك.</small></div>';
  if(!C.news.length)h+='<p class="muted">مفيش أخبار يدوية — الموقع شغال بالنشرة الأوتوماتيك دلوقتي.</p>';
  C.news.forEach(function(n,i){h+='<div class="card">'+(n.img?'<img class="thumb" src="'+esc(n.img)+'">':'')+
    '<span class="chip">'+esc(n.cat||'عام')+'</span> <small class="muted">'+esc(fmtTs(n.ts))+'</small>'+
    inp('news.'+i+'.title',n.title,'العنوان')+inp('news.'+i+'.body',n.body,'النص',1)+inp('news.'+i+'.img',n.img,'لينك الصورة')+inp('news.'+i+'.src',n.src,'لينك المصدر')+
    sel('news.'+i+'.cat',n.cat||'عام',CATS)+
    '<div class="row"><span class="s"><button class="g mini" data-a="upn" data-i="'+i+'">↑</button> <button class="g mini" data-a="dnn" data-i="'+i+'">↓</button></span><span class="s"><button class="danger mini" data-a="deln" data-i="'+i+'">حذف الخبر</button></span></div></div>';});}

 if(TAB==='banners'){
  h+='<div class="card"><b>➕ بانر جديد</b> <span class="chip">'+C.banners.length+' / 10</span>'+
   '<select id="bkind"><option value="image">صورة</option><option value="video">فيديو (لينك يوتيوب/انستا)</option><option value="video_file">فيديو مرفوع (mp4 من موبايلك)</option></select>'+
   '<input id="btitle" placeholder="اسم العميل / عنوان البانر">'+
   '<input id="bimg" placeholder="لينك صورة البانر"><input id="bfile" type="file" accept="image/*"><small class="muted">ارفع صورة من موبايلك أو حط لينك جاهز.</small>'+
   '<input id="bvid" placeholder="لينك الفيديو (لو النوع لينك فيديو)">'+
   '<input id="bvidfile" type="file" accept="video/mp4"><small class="muted">الفيديو المرفوع: mp4 لحد ٢٠ ميجا.</small>'+
   '<input id="burl" placeholder="لينك العميل (اللي يفتح لما حد يدوس)">'+
   '<div class="dates"><label>من تاريخ<input id="bstart" type="date"></label><label>لتاريخ<input id="bend" type="date"></label></div>'+
   '<small class="muted">البانر بيظهر أول يوم البداية وبيختفي لوحده بعد يوم النهاية. سيب التواريخ فاضية لو عايزه دايم.</small>'+
   '<select id="bplace">'+PLACES.map(function(o){return '<option value="'+o.v+'">'+o.t+'</option>'}).join('')+'</select>'+
   '<button id="badd" class="primary">إضافة البانر</button></div>';
  if(!C.banners.length)h+='<p class="muted">مفيش بانرات دلوقتي.</p>';
  C.banners.forEach(function(b,i){h+='<div class="card">'+(b.img?'<img class="thumb" src="'+esc(b.img)+'">':'')+
    '<span class="chip">'+(b.kind==='video_file'?'فيديو مرفوع':(b.kind==='video'?'فيديو لينك':'صورة'))+'</span> <span class="chip">'+esc((PLACES.filter(function(p){return p.v===b.place})[0]||{}).t||'فوق')+'</span> '+(b.active===false?'<span class="chip" style="color:#ffb3b8">متوقف</span>':'')+
    inp('banners.'+i+'.title',b.title,'العنوان')+inp('banners.'+i+'.img',b.img,'لينك الصورة')+inp('banners.'+i+'.vid',b.vid,'لينك الفيديو')+inp('banners.'+i+'.url',b.url,'لينك العميل')+
    '<div class="dates"><label>من<input type="date" data-p="banners.'+i+'.start" value="'+esc(b.start||'')+'"></label><label>لـ<input type="date" data-p="banners.'+i+'.end" value="'+esc(b.end||'')+'"></label></div>'+
    sel('banners.'+i+'.place',b.place||'top',PLACES)+
    '<label><input type="checkbox" data-c="banners.'+i+'.active"'+(b.active!==false?' checked':'')+'> شغال</label>'+
    '<div class="row"><span class="s"><button class="g mini" data-a="upb" data-i="'+i+'">↑</button> <button class="g mini" data-a="dnb" data-i="'+i+'">↓</button></span><span class="s"><button class="danger mini" data-a="delb" data-i="'+i+'">حذف البانر</button></span></div></div>';});}

 if(TAB==='videos'){
  h+='<div class="card"><b>➕ إضافة فيديو</b><input id="vtitle" placeholder="عنوان الفيديو"><input id="vfile" type="file" accept="video/mp4"><button id="vadd" class="primary">رفع وإضافة</button><br><small class="muted">فيديو mp4 لحد حوالي ٢٠ ميجا.</small></div>';
  C.videos.forEach(function(v,i){h+='<div class="card"><div class="row"><video class="thumb" src="'+esc(v.src)+'" muted></video>'+inp('videos.'+i+'.title',v.title,'العنوان')+'<span class="s"><label><input type="checkbox" data-c="videos.'+i+'.visible"'+(v.visible!==false?' checked':'')+'> ظاهر</label><button class="g mini" data-a="upv" data-i="'+i+'">↑</button> <button class="g mini" data-a="dnv" data-i="'+i+'">↓</button> <button class="danger mini" data-a="delv" data-i="'+i+'">حذف</button></span></div></div>'});}

 if(TAB==='plans'){C.plans.forEach(function(p,i){h+='<div class="card"><div class="row">'+inp('plans.'+i+'.name',p.name,'الاسم')+inp('plans.'+i+'.price',p.price,'السعر')+inp('plans.'+i+'.unit',p.unit,'الوحدة')+inp('plans.'+i+'.tag',p.tag,'شارة (اختياري)')+'</div>'+inp('plans.'+i+'.features',(p.features||[]).join('\n'),'المزايا (سطر لكل ميزة)',1)+inp('plans.'+i+'.cta',p.cta,'نص الزرار')+'<label><input type="checkbox" data-c="plans.'+i+'.popular"'+(p.popular?' checked':'')+'> مميزة</label> <button class="danger mini" data-a="delp" data-i="'+i+'">حذف الباقة</button></div>'});h+='<button data-a="addp" class="ghost">+ باقة</button>';}

 if(TAB==='links'){['app','me'].forEach(function(g){h+='<h3>'+(g==='app'?'زين أرينا':'محمد رجب')+'</h3>';C.links[g].forEach(function(l,i){h+='<div class="card"><div class="row">'+inp('links.'+g+'.'+i+'.icon',l.icon,'أيقونة')+inp('links.'+g+'.'+i+'.title',l.title,'العنوان')+inp('links.'+g+'.'+i+'.sub',l.sub,'وصف')+inp('links.'+g+'.'+i+'.url',l.url,'الرابط')+'<button class="danger mini s" data-a="dell" data-g="'+g+'" data-i="'+i+'">حذف</button></div></div>'});h+='<button data-a="addl" data-g="'+g+'" class="ghost">+ لينك</button>'})}

 if(TAB==='faq'){C.faq.forEach(function(q,i){h+='<div class="card">'+inp('faq.'+i+'.q',q.q,'السؤال')+inp('faq.'+i+'.a',q.a,'الإجابة',1)+'<button class="danger mini" data-a="delf" data-i="'+i+'">حذف</button></div>'});h+='<button data-a="addf" class="ghost">+ سؤال</button>';}

 if(TAB==='texts'){
  h+='<div class="card"><b>✏️ نصوص الموقع</b><small class="muted">سيب أي خانة فاضية لو عايز النص الأصلي.</small>'+
   '<label>الجملة تحت العنوان الرئيسي</label>'+inp('texts.hero_sub',C.texts.hero_sub,'',1)+
   '<label>عنوان البوستر الكبير</label>'+inp('texts.poster_title',C.texts.poster_title,'')+
   '<label>السطر تحت عنوان البوستر</label>'+inp('texts.poster_sub',C.texts.poster_sub,'')+
   '<label>الملاحظة تحت قسم المباريات</label>'+inp('texts.matches_note',C.texts.matches_note,'')+
   '<label>الملاحظة تحت قسم الأخبار</label>'+inp('texts.news_note',C.texts.news_note,'')+'</div>';}

 if(TAB==='stats'){
  h+='<div class="card"><b>📊 إحصائيات البانرات</b><div id="stats-box"><p class="muted">جاري التحميل...</p></div></div>';}
 $('view').innerHTML=h;
 if(TAB==='stats')loadStats();
}

/* ---------- stats ---------- */
function loadStats(){var box=$('stats-box');if(!box)return;
 if(!(C.stats&&C.stats.endpoint)){box.innerHTML='<p class="muted">الإحصائيات محتاجة خطوة واحدة على السيرفر (دالة في Supabase) — جاهزة للتركيب وأول ما تتعمل هتظهر هنا عدد المشاهدات والكليك لكل بانر.</p>';return;}
 fetch(C.stats.endpoint+'?site=zain').then(function(r){return r.json()}).then(function(rows){
  var map={};(rows||[]).forEach(function(r){map[r.banner]=r;});
  var h='<div class="stat-grid">';
  C.banners.forEach(function(b,i){var id=b.id||('b'+i),r=map[id]||{};h+='<div class="stat-box"><b>'+(r.views||0)+'</b>مشاهدة<br><b>'+(r.clicks||0)+'</b>كليك<br><small class="muted">'+esc(b.title||id)+'</small></div>';});
  box.innerHTML=h+'</div>';}).catch(function(){box.innerHTML='<p class="muted">مش قادر أجيب الإحصائيات دلوقتي.</p>';});}

/* ---------- editing events ---------- */
$('view').addEventListener('input',function(e){var t=e.target;if(t.dataset.p)setp(t.dataset.p,t.value)});
$('view').addEventListener('change',function(e){var t=e.target;if(t.dataset.c)setp(t.dataset.c,t.checked);else if(t.dataset.p&&t.tagName==='SELECT')setp(t.dataset.p,t.value)});

function uploadAsset(file,prefix,maxMB,cb,errcb){
  if(file.size>maxMB*1e6)return errcb('الملف كبير (أقصى '+maxMB+' ميجا)');
  var ext=(file.name.match(/\.[a-z0-9]+$/i)||['.bin'])[0].toLowerCase();
  var name='assets/'+prefix+'-'+Date.now()+ext,rd=new FileReader();
  msg('جاري الرفع...');
  rd.onload=function(){var s=rd.result.split(',')[1];
    fetch(API+name,{method:'PUT',headers:hdr(),body:JSON.stringify({message:'admin: add '+prefix,content:s,branch:'main'})}).then(function(r){
      if(!r.ok)throw new Error('فشل الرفع '+r.status);return r.json()}).then(function(){cb(name)}).catch(function(x){errcb(x.message)});};
  rd.onerror=function(){errcb('مش قادر أقرأ الملف')};
  rd.readAsDataURL(file);}

$('view').addEventListener('click',function(e){
 var b=e.target.closest('[data-a],#nadd,#badd,#vadd');if(!b)return;
 var a=b.dataset.a,i=+b.dataset.i,g=b.dataset.g;

 if(b.id==='nadd'){var t=$('ntitle').value.trim();if(!t)return msg('اكتب عنوان الخبر','err');
   var n={title:t,body:$('nbody').value.trim(),img:$('nimg').value.trim(),src:$('nsrc').value.trim(),cat:$('ncat').value,ts:new Date().toISOString()};
   var f=$('nfile').files[0];
   if(f){uploadAsset(f,'newsimg',5,function(name){n.img=name;C.news.unshift(n);render();msg('اترفعت الصورة. دوس حفظ ونشر.')},function(x){msg(x,'err')});}
   else{C.news.unshift(n);render();msg('اتضاف. دوس حفظ ونشر.')}return;}

 if(b.id==='badd'){if(C.banners.length>=10)return msg('وصلت الحد الأقصى (10 بانرات). امسح واحد الأول.','err');
   var kind=$('bkind').value,bt=$('btitle').value.trim(),bu=$('burl').value.trim(),bv=$('bvid').value.trim();
   if(kind==='video'&&!bv)return msg('حط لينك الفيديو','err');
   if(kind==='video_file'&&!$('bvidfile').files[0])return msg('اختار ملف الفيديو من موبايلك','err');
   if(kind==='image'&&!$('bimg').value.trim()&&!$('bfile').files[0])return msg('حط صورة البانر (رفع أو لينك)','err');
   if(!bu&&kind==='image')return msg('حط لينك العميل','err');
   var nb={id:'b'+Date.now(),kind:kind,title:bt,img:$('bimg').value.trim(),vid:bv,url:bu||bv,start:$('bstart').value,end:$('bend').value,place:$('bplace').value,active:true};
   var done=function(){C.banners.push(nb);render();msg('اتضاف. دوس حفظ ونشر.')};
   if(kind==='video_file'){uploadAsset($('bvidfile').files[0],'bannervid',20,function(name){nb.vid=name;if(!nb.url)nb.url='';done()},function(x){msg(x,'err')});return;}
   var bf=$('bfile').files[0];
   if(bf){uploadAsset(bf,'banner',5,function(name){nb.img=name;done()},function(x){msg(x,'err')});}
   else{done()}return;}

 if(b.id==='vadd'){var vf=$('vfile').files[0],vt=$('vtitle').value.trim()||'فيديو جديد';if(!vf)return msg('اختار ملف فيديو','err');
   uploadAsset(vf,'vid',25,function(name){C.videos.push({title:vt,src:name,visible:true});render();msg('اترفع. دوس حفظ ونشر عشان يظهر.')},function(x){msg(x,'err')});return;}

 if(a==='upn')swap(C.news,i,i-1);else if(a==='dnn')swap(C.news,i,i+1);
 else if(a==='deln'){if(confirm('حذف الخبر؟'))C.news.splice(i,1)}
 else if(a==='upb')swap(C.banners,i,i-1);else if(a==='dnb')swap(C.banners,i,i+1);
 else if(a==='delb'){if(confirm('حذف البانر؟'))C.banners.splice(i,1)}
 else if(a==='upv')swap(C.videos,i,i-1);else if(a==='dnv')swap(C.videos,i,i+1);
 else if(a==='delv'){if(!confirm('حذف الفيديو من الموقع؟'))return;var v=C.videos[i];C.videos.splice(i,1);if(v.src.indexOf('assets/')===0&&confirm('تمسح ملف الفيديو نفسه من المستودع كمان؟'))delFile(v.src)}
 else if(a==='delp'){if(confirm('حذف الباقة؟'))C.plans.splice(i,1)}
 else if(a==='addp')C.plans.push({name:'باقة جديدة',price:'٠',unit:'ج.م',features:[],cta:'اشترك من التطبيق',popular:false,tag:''});
 else if(a==='dell'){if(confirm('حذف اللينك؟'))C.links[g].splice(i,1)}
 else if(a==='addl')C.links[g].push({icon:'🔗',title:'لينك جديد',sub:'',url:'https://'});
 else if(a==='delf'){if(confirm('حذف السؤال؟'))C.faq.splice(i,1)}
 else if(a==='addf')C.faq.push({q:'سؤال جديد',a:''});
 else return;
 render();});

function delFile(p){fetch(API+p+'?ref=main',{headers:hdr()}).then(function(r){return r.json()}).then(function(j){return fetch(API+p,{method:'DELETE',headers:hdr(),body:JSON.stringify({message:'admin: delete file',sha:j.sha,branch:'main'})})}).then(function(r){msg(r.ok?'اتمسح الملف':'مقدرتش أمسح الملف',r.ok?'ok':'err')}).catch(function(){})}

initLogin();
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
