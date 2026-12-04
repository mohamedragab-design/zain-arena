(function(){
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]});}
  function safeUrl(u){u=String(u||'');return /^(https?:|\/|assets\/|#)/.test(u)?u:'#';}
  function ago(ts){if(ts==null||ts==='')return'';var d=new Date(isNaN(Number(ts))?ts:Number(ts));if(isNaN(d))return'';var s=(Date.now()-d.getTime())/1000;if(s<0)s=0;
    if(s<3600){var m=Math.max(1,Math.round(s/60));return 'منذ '+m+' دقيقة';}
    if(s<86400){var h=Math.round(s/3600);return 'منذ '+h+(h===1?' ساعة':' ساعات');}
    var dd=Math.round(s/86400);return 'منذ '+dd+(dd===1?' يوم':' أيام');}
  function ytb(u){var m=String(u||'').match(/(?:youtube\.com\/(?:watch\?v=|shorts\/)|youtu\.be\/)([\w-]{6,})/);return m?'https://img.youtube.com/vi/'+m[1]+'/hqdefault.jpg':'';}
  function beacon(c,type,id){try{if(c.stats&&c.stats.endpoint){fetch(c.stats.endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type:type,banner:id,site:'zain',at:Date.now()}),keepalive:true}).catch(function(){});}}catch(e){}}

  fetch('content.json?t='+Date.now()).then(function(r){return r.json()}).then(function(c){
    var IG='https://www.instagram.com/zain_arena',YT='https://www.youtube.com/@zain-arena',DL='https://play.google.com/store/apps/details?id=com.zainarena.sports';

    // ===== Texts overrides =====
    if(c.texts){
      function txt(sel,key){var v=c.texts[key];if(v){var el=document.querySelector(sel);if(el)el.textContent=v;}}
      txt('.hero-sub','hero_sub');
      txt('.poster-title h2','poster_title');
      txt('.poster-title p','poster_sub');
      txt('#news .mnote','news_note');
      txt('#matches .mnote','matches_note');
    }

    // ===== Ad banners (image / video link, dated, placed, tracked) =====
    if(c.banners&&c.banners.length){
      var st=document.createElement('style');st.textContent=
        '.ad-slot{max-width:960px;margin:14px auto;padding:0 14px;position:relative;z-index:2}'+
        '.ad-ban{display:block;position:relative;border-radius:14px;overflow:hidden;border:1px solid rgba(255,255,255,.15)}'+
        '.ad-ban img{width:100%;display:block;height:200px;object-fit:cover}'+'video.ad-ban{width:100%;display:block;border-radius:14px;height:200px;object-fit:cover;background:#000}'+'@media(min-width:700px){.ad-ban img,video.ad-ban{height:300px}}'+
        '.ad-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:44px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.8);pointer-events:none}'+
        '.ad-tag{display:block;font-size:11px;opacity:.55;margin-top:4px}'+
        '.news-toast{position:fixed;bottom:14px;left:14px;right:14px;max-width:520px;margin:0 auto;background:#22334f;color:#f4f7ff;border:1px solid rgba(255,255,255,.2);border-radius:14px;padding:12px 14px;z-index:9999;box-shadow:0 10px 30px rgba(0,0,0,.4);font-size:14px}'+
        '.news-toast b{color:#3dff6a}.news-toast a{color:#3dff6a;font-weight:700}.news-toast .nt-x{float:left;border:0;background:none;color:#9fb0cc;font-size:16px;cursor:pointer}';
      document.head.appendChild(st);
      var now=new Date();
      var vis=c.banners.slice(0,10).filter(function(b){
        if(!b||b.active===false)return false;
        if(b.start&&now<new Date(b.start+'T00:00:00'))return false;
        if(b.end&&now>new Date(b.end+'T23:59:59'))return false;
        return (b.img||b.vid)&&(b.url||b.vid);
      });
      var slots={top:[],mid:[],bottom:[]};
      vis.forEach(function(b){var p=slots[b.place]?b.place:'top';slots[p].push(b);});
      function banEl(b,i){
        var d=document.createElement('div');d.className='ad-slot';
        if(b.kind==='video_file'&&b.vid){
          d.innerHTML='<video class="ad-ban" style="width:100%;display:block;border-radius:14px" src="'+esc(safeUrl(b.vid))+'" controls playsinline preload="metadata"></video>'+
            (b.url?'<a href="'+esc(safeUrl(b.url))+'" target="_blank" rel="noopener sponsored" style="color:#3dff6a;font-size:13px;font-weight:700">زور العميل ←</a> ':'')+'<small class="ad-tag">إعلان</small>';
          var vv=d.firstChild;
          if('IntersectionObserver' in window){var sv=false,iov=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!sv){sv=true;beacon(c,'view',b.id||('b'+i));iov.disconnect();}});},{threshold:.5});iov.observe(vv);}
          var lk=d.querySelector('a');if(lk)lk.addEventListener('click',function(){beacon(c,'click',b.id||('b'+i));});
          return d;
        }
        var tgt=safeUrl(b.url||b.vid||'#'),img=b.img||ytb(b.vid);
        d.innerHTML='<a class="ad-ban" href="'+esc(tgt)+'" target="_blank" rel="noopener sponsored">'+
          (img?'<img src="'+esc(safeUrl(img))+'" alt="'+esc(b.title||'إعلان')+'" loading="lazy">':'<span style="display:block;padding:26px 16px;text-align:center;font-weight:700">'+esc(b.title||'إعلان')+'</span>')+
          (b.kind==='video'?'<span class="ad-play">▶</span>':'')+'</a><small class="ad-tag">إعلان</small>';
        var a=d.firstChild;
        a.addEventListener('click',function(){beacon(c,'click',b.id||('b'+i));});
        if('IntersectionObserver' in window){
          var seen=false,io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&!seen){seen=true;beacon(c,'view',b.id||('b'+i));io.disconnect();}});},{threshold:.5});
          io.observe(a);
        }
        return d;
      }
      function place(list,anchor,after){
        if(!list.length||!anchor)return;
        list.forEach(function(b,i){var el=banEl(b,i);if(after)anchor.parentNode.insertBefore(el,anchor.nextSibling);else anchor.parentNode.insertBefore(el,anchor);});
      }
      place(slots.top,document.querySelector('.ticker'),true);
      place(slots.mid,document.getElementById('news'),true);
      place(slots.bottom,document.querySelector('footer'),false);
    }

    // ===== Manual news (overrides auto feed when present) =====
    if(c.news&&c.news.length){
      var nl=document.getElementById('n-list');
      if(nl){nl.innerHTML=c.news.map(function(n){
        return '<div class="ncard">'+(n.img?'<img src="'+esc(safeUrl(n.img))+'" alt="" loading="lazy" onerror="this.remove()">':'')+
          (n.cat?'<span class="ncat" style="display:inline-block;font-size:11px;background:#2d4266;color:#9fe6b4;border-radius:99px;padding:2px 10px;margin-bottom:6px">'+esc(n.cat)+'</span>':'')+
          '<h3>'+esc(n.title)+'</h3><p>'+esc(n.body||'')+'</p>'+
          (n.src?'<a href="'+esc(safeUrl(n.src))+'" target="_blank" rel="noopener" style="color:#3dff6a;font-size:13px">المصدر</a> ':'')+
          '<span class="ntime">'+esc(ago(n.ts))+'</span></div>';}).join('');}
      // In-site new-news toast (placeholder for future app push via Firebase)
      try{
        var latest=c.news[0],seen=localStorage.getItem('za_news_seen')||'';
        if(latest&&latest.ts&&latest.ts>seen){
          var t=document.createElement('div');t.className='news-toast';
          t.innerHTML='<button class="nt-x" aria-label="إغلاق">✕</button><b>📰 خبر جديد:</b> '+esc(latest.title)+' <a href="#news">شوف الأخبار</a>';
          document.body.appendChild(t);
          var done=function(){localStorage.setItem('za_news_seen',latest.ts);if(t.parentNode)t.remove();};
          t.querySelector('.nt-x').onclick=done;t.querySelector('a').addEventListener('click',done);
          setTimeout(done,20000);
        }
      }catch(e){}
    }

    // ===== Existing sections =====
    if(c.videos){var stk=document.querySelector('.vid-stack');if(stk){stk.innerHTML=c.videos.filter(function(v){return v.visible!==false}).map(function(v){
      return '<div class="vid-wrap"><div class="vid-title">'+esc(v.title)+'</div><video class="vid-v" src="'+esc(safeUrl(v.src))+'" controls playsinline preload="metadata"></video><div class="vid-links"><a href="'+IG+'" target="_blank" rel="noopener">انستجرام</a><a href="'+YT+'" target="_blank" rel="noopener">يوتيوب</a><a href="'+DL+'">حمّل التطبيق</a></div></div>';}).join('');}}
    if(c.plans){var pl=document.querySelector('.plans');if(pl){pl.innerHTML=c.plans.map(function(p){
      return '<div class="plan in'+(p.popular?' popular':'')+'">'+(p.tag?'<div class="pop-tag">'+esc(p.tag)+'</div>':'')+'<h3>'+esc(p.name)+'</h3><div class="price"><b>'+esc(p.price)+'</b> '+esc(p.unit)+'</div><ul>'+(p.features||[]).map(function(f){return '<li>'+esc(f)+'</li>'}).join('')+'</ul><a href="'+DL+'" class="btn '+(p.popular?'btn-lime':'btn-ghost')+'">'+esc(p.cta)+'</a></div>';}).join('');}}
    if(c.links){var cols=document.querySelectorAll('.links-col');function card(l){var ext=/^https?:/.test(l.url)&&l.url.indexOf('play.google.com')<0;return '<a class="link-card" href="'+esc(safeUrl(l.url))+'"'+(ext?' target="_blank" rel="noopener"':'')+'><span class="lk-ico">'+esc(l.icon)+'</span><span class="lk-t"><b>'+esc(l.title)+'</b><small>'+esc(l.sub)+'</small></span><span class="lk-go">←</span></a>';}
      if(cols[0]&&c.links.app)cols[0].innerHTML='<h3>زين أرينا</h3>'+c.links.app.map(card).join('');
      if(cols[1]&&c.links.me)cols[1].innerHTML='<h3>محمد رجب</h3>'+c.links.me.map(card).join('');}
    if(c.faq){var fl=document.getElementById('faq-list');if(fl)fl.innerHTML=c.faq.map(function(x){return '<details class="faq-item"><summary>'+esc(x.q)+'</summary><p>'+esc(x.a)+'</p></details>'}).join('');}
  }).catch(function(){});
  var t=document.getElementById('to-top');
  if(t){window.addEventListener('scroll',function(){t.classList.toggle('show',scrollY>900)},{passive:true});t.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});}

  // ===== Web push opt-in (activates once the Supabase backend is live) =====
  var PUSH_ENABLED=true;
  var VAPID_PUBLIC='BAQllUbEwVYWFkEQxyC4ttNdW7KDmrHglGj-FOufc1WNtI1iJqO8sWCTc6LwnIlmYsUfuqUBsgEegjIZm0RZCqM';
  var SB_URL='https://ggfszanqfmipjusvmyta.supabase.co';
  var SB_KEY='sb_publishable_e9vphZwluitGN0wxdQkEGQ_d9tN4Ikg';
  function b64toU8(s){var p='='.repeat((4-s.length%4)%4),b=atob((s+p).replace(/-/g,'+').replace(/_/g,'/')),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;}
  function saveSub(sub){var j=sub.toJSON();
    return fetch(SB_URL+'/rest/v1/push_subscriptions',{method:'POST',headers:{apikey:SB_KEY,Authorization:'Bearer '+SB_KEY,'Content-Type':'application/json',Prefer:'resolution=merge-duplicates'},body:JSON.stringify({endpoint:j.endpoint,keys:j.keys})});}
  function subscribePush(){
    return navigator.serviceWorker.register('/push-sw.js').then(function(reg){
      return Notification.requestPermission().then(function(perm){
        if(perm!=='granted')return;
        return reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64toU8(VAPID_PUBLIC)}).then(function(sub){
          return saveSub(sub).then(function(r){if(r.ok){try{localStorage.setItem('za_push','1')}catch(e){}var b=document.getElementById('za-push-banner');if(b)b.remove();}});});});});}
  if(PUSH_ENABLED&&'serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window&&Notification.permission==='default'){
    var seenBanner='';try{seenBanner=localStorage.getItem('za_push_banner')||''}catch(e){}
    if(!seenBanner){
      var pb=document.createElement('div');pb.id='za-push-banner';
      pb.style.cssText='position:fixed;bottom:14px;left:14px;right:14px;max-width:520px;margin:0 auto;background:#22334f;color:#f4f7ff;border:1px solid rgba(255,255,255,.2);border-radius:14px;padding:12px 14px;z-index:9999;box-shadow:0 10px 30px rgba(0,0,0,.4);font-size:14px';
      pb.innerHTML='<b style="color:#3dff6a">🔔 عايز يوصلك كل خبر جديد؟</b> فعّل الإشعارات وهيوصلك الخبر على تليفونك على طول. <button id="za-push-yes" style="background:#3dff6a;color:#04110a;border:0;border-radius:10px;padding:8px 16px;font:inherit;font-weight:700;cursor:pointer;margin-top:8px">فعّل الإشعارات</button> <button id="za-push-no" style="background:none;border:0;color:#9fb0cc;font:inherit;cursor:pointer;margin-top:8px">لأ شكرًا</button>';
      document.body.appendChild(pb);
      pb.querySelector('#za-push-yes').onclick=function(){try{localStorage.setItem('za_push_banner','1')}catch(e){}subscribePush().catch(function(){pb.remove()});};
      pb.querySelector('#za-push-no').onclick=function(){try{localStorage.setItem('za_push_banner','1')}catch(e){}pb.remove();};
    }
  }
})();
