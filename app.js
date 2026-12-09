// ZAIN ARENA site effects
(function(){
  "use strict";

  // Preloader: play the bar animation, then clear it. Never wait for window.load —
  // team logos come from a third-party CDN and one slow image used to keep the splash
  // covering the whole site (20s+ on a 3G connection).
  function hidePreloader(){
    var p = document.getElementById('preloader');
    if (p && p.className.indexOf('done') === -1) { p.className += ' done'; }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function(){ setTimeout(hidePreloader, 1700); });
  } else {
    setTimeout(hidePreloader, 1700);
  }
  setTimeout(hidePreloader, 2400);   // hard cap, even if the DOM is late

  // Lenis smooth scroll
  var lenis = null;
  if (window.Lenis) {
    lenis = new Lenis({ duration: 1.15, smoothWheel: true });
    function raf(t){ lenis.raf(t); requestAnimationFrame(raf); }
    requestAnimationFrame(raf);
  }

  // Anchor links via Lenis
  document.querySelectorAll('a[href^="#"]').forEach(function(a){
    a.addEventListener('click', function(e){
      var id = a.getAttribute('href');
      if (id.length > 1) {
        var el = document.querySelector(id);
        if (el) { e.preventDefault(); lenis ? lenis.scrollTo(el, {offset:-80}) : el.scrollIntoView({behavior:'smooth'}); }
      }
    });
  });

  // Progress bar + FAB
  var pg=document.querySelector('#progress span'), fab=document.getElementById('fab');
  window.addEventListener('scroll',function(){var s=document.documentElement;pg.style.width=(scrollY/(s.scrollHeight-innerHeight)*100)+'%';if(fab)fab.classList.toggle('show',scrollY>700);},{passive:true});
  // Nav scroll state
  var nav = document.getElementById('nav');
  window.addEventListener('scroll', function(){ nav.classList.toggle('scrolled', window.scrollY > 40); }, {passive:true});

  // Custom cursor
  var dot = document.querySelector('.cursor-dot'), glow = document.querySelector('.cursor-glow');
  var mx = innerWidth/2, my = innerHeight/2, gx = mx, gy = my;
  document.addEventListener('mousemove', function(e){
    mx = e.clientX; my = e.clientY;
    if (dot) dot.style.transform = 'translate(' + (mx-4) + 'px,' + (my-4) + 'px)';
  });
  (function cursorLoop(){
    gx += (mx-gx)*0.12; gy += (my-gy)*0.12;
    if (glow) glow.style.transform = 'translate(' + (gx-170) + 'px,' + (gy-170) + 'px)';
    requestAnimationFrame(cursorLoop);
  })();

  // Particles (stadium dust)
  // Hero phone tilt
  var phone = document.getElementById('hero-phone');
  var hv = document.querySelector('.hero-visual');
  if (phone && hv && matchMedia('(hover:hover)').matches){
    hv.addEventListener('mousemove', function(e){
      var r = hv.getBoundingClientRect();
      var rx = ((e.clientY - r.top)/r.height - .5) * -14;
      var ry = ((e.clientX - r.left)/r.width - .5) * 14;
      phone.style.transform = 'rotateX('+rx+'deg) rotateY('+ry+'deg)';
    });
    hv.addEventListener('mouseleave', function(){ phone.style.transform = 'rotateX(0) rotateY(0)'; });
  }

  // Small tilt on cards
  if (matchMedia('(hover:hover)').matches){
    document.querySelectorAll('.tilt-sm').forEach(function(el){
      el.addEventListener('mousemove', function(e){
        var r = el.getBoundingClientRect();
        var rx = ((e.clientY - r.top)/r.height - .5) * -10;
        var ry = ((e.clientX - r.left)/r.width - .5) * 10;
        el.style.transform = 'perspective(700px) rotateX('+rx+'deg) rotateY('+ry+'deg) translateY(-6px)';
      });
      el.addEventListener('mouseleave', function(){ el.style.transform = ''; });
    });
  }

  // Spotlight cards
  document.querySelectorAll('.spotlight').forEach(function(el){
    el.addEventListener('mousemove', function(e){
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', ((e.clientX-r.left)/r.width*100)+'%');
      el.style.setProperty('--my', ((e.clientY-r.top)/r.height*100)+'%');
    });
  });

  // Magnetic buttons
  if (matchMedia('(hover:hover)').matches){
    document.querySelectorAll('.magnetic').forEach(function(el){
      el.addEventListener('mousemove', function(e){
        var r = el.getBoundingClientRect();
        var x = (e.clientX - r.left - r.width/2)*.25;
        var y = (e.clientY - r.top - r.height/2)*.35;
        el.style.transform = 'translate('+x+'px,'+y+'px)';
      });
      el.addEventListener('mouseleave', function(){ el.style.transform=''; });
    });
  }

  // GSAP reveals + counters
  if (window.gsap){
    gsap.registerPlugin(ScrollTrigger);
    if (lenis) lenis.on('scroll', ScrollTrigger.update);
    // Hero reveals play on load, not on scroll
    document.querySelectorAll('[data-count]').forEach(function(el){
      var end = parseInt(el.dataset.count,10);
      ScrollTrigger.create({trigger:el, start:'top 90%', once:true, onEnter:function(){
        gsap.fromTo(el, {innerText:0}, {innerText:end, duration:1.6, snap:{innerText:1}, ease:'power2.out',
          onUpdate:function(){ el.innerText = Math.round(parseFloat(el.innerText)); }, onComplete:function(){ el.innerText = end; }});
      }});
    });
  } else {
    document.querySelectorAll('.reveal').forEach(function(el){ el.style.opacity=1; el.style.transform='none'; });
  }

  // Football kick (scroll driven, smooth)
  (function(){
    var k=document.getElementById('kick'); if(!k) return;
    var ball=document.getElementById('kick-ball'), sh=document.getElementById('kick-shadow'), tx=document.getElementById('kick-txt');
    function upd(){
      var r=k.getBoundingClientRect(), vh=innerHeight;
      var p=(vh-r.top)/(vh+r.height*0.4); p=Math.max(0,Math.min(1,p*1.25-0.1)); p=Math.min(1,p);
      var W=k.clientWidth, bw=ball.offsetWidth, H=k.clientHeight;
      var x0=W-bw-30, x1=50, x=x0+(x1-x0)*p;
      var arc=Math.sin(Math.PI*Math.min(1,p*1.0))*(H*0.55);
      var ground=H-bw-26, y=ground-arc*(1-p*0.3);
      ball.style.transform='translate('+x+'px,'+y+'px) rotate('+(-p*1080)+'deg)';
      sh.style.transform='translate('+(x+4)+'px,0) scale('+(1-arc/H*0.6)+')';
      if(p>=0.97) tx.classList.add('on'); else if(p<0.7) tx.classList.remove('on');
    }
    upd(); window.addEventListener('scroll',upd,{passive:true}); window.addEventListener('resize',upd);
  })();

  // Stable reveals: show once, never hide again
  (function(){
    var els=[].slice.call(document.querySelectorAll('.reveal'));
    function show(e){e.classList.add('in');}
    if(!('IntersectionObserver' in window)){els.forEach(show);return;}
    var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){show(x.target);io.unobserve(x.target);}});},{threshold:0,rootMargin:'0px 0px -5% 0px'});
    els.forEach(function(e){io.observe(e);});
    setTimeout(function(){els.forEach(function(e){if(e.getBoundingClientRect().top<innerHeight*1.2)show(e);});},2200);
    window.addEventListener('load',function(){setTimeout(function(){els.forEach(function(e){if(e.getBoundingClientRect().top<innerHeight)show(e);});},300);});
  })();
  // Safety net: never leave content invisible
  setTimeout(function(){
    document.querySelectorAll('.reveal').forEach(function(el){
      if (parseFloat(getComputedStyle(el).opacity) < 0.05 && el.getBoundingClientRect().top < innerHeight){
        el.style.opacity = 1; el.style.transform = 'none';
      }
    });
  }, 5000);

  // Video hover preview + modal
  var modal = document.getElementById('vid-modal');
  var vmv = document.getElementById('vm-video');
  document.querySelectorAll('.vid').forEach(function(v){
    var vid = v.querySelector('video');
    v.addEventListener('mouseenter', function(){ vid.play().catch(function(){}); });
    v.addEventListener('mouseleave', function(){ vid.pause(); });
    v.addEventListener('click', function(){
      vmv.src = v.dataset.src; modal.classList.add('open'); vmv.play().catch(function(){});
      if (lenis) lenis.stop();
    });
  });
  function closeModal(){ modal.classList.remove('open'); vmv.pause(); vmv.src=''; if (lenis) lenis.start(); }
  modal.querySelector('.vm-backdrop').addEventListener('click', closeModal);
  modal.querySelector('.vm-close').addEventListener('click', closeModal);
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') closeModal(); });
})();
