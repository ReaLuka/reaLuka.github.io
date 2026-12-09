(function(){
  'use strict';
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- old single-page links keep working ---- */
  (function(){
    var map={'gloomy':'work/gloomy-land.html','space-station':'work/space-station.html','red-forest':'work/red-forest.html','mission-ares':'work/mission-ares.html','weasel':'work/weasel-studio.html','chest':'work/japanese-chest.html','live-xr':'#work','games':'#work','scanning':'#work'};
    var h=(location.hash||'').slice(1);
    if(document.getElementById('grid')&&map[h]&&!document.getElementById(h)){
      if(map[h].charAt(0)==='#'){location.replace(map[h]);}else{location.replace(map[h]);}
    }
  })();

  /* ---- protection: no context menu, drag or download on media ---- */
  document.addEventListener('contextmenu',function(e){
    if(e.target.closest&&e.target.closest('img,video,.card-img,.reel,.clip,.shot,.lb-stage,.vid'))e.preventDefault();
  });
  document.addEventListener('dragstart',function(e){if(e.target.tagName==='IMG'||e.target.tagName==='VIDEO')e.preventDefault();});
  [].forEach.call(document.querySelectorAll('video'),function(v){
    v.setAttribute('controlsList','nodownload noremoteplayback');
    v.setAttribute('disablePictureInPicture','');
  });
  [].forEach.call(document.querySelectorAll('img'),function(i){i.draggable=false;});

  /* ---- hero reel ---- */
  (function(){
    var v=document.getElementById('reel'), b=document.getElementById('reel-btn');
    if(!v||!b)return;
    function label(){var p=v.paused;b.textContent=p?'Play':'Pause';b.setAttribute('aria-label',p?'Play the background video':'Pause the background video');}
    if(reduce){v.removeAttribute('autoplay');v.pause();}
    b.addEventListener('click',function(){if(v.paused){v.play();}else{v.pause();}});
    v.addEventListener('play',label);v.addEventListener('pause',label);label();
  })();

  /* ---- YouTube click-to-load ---- */
  [].forEach.call(document.querySelectorAll('.vid'),function(v){
    var btn=v.querySelector('.vid-btn'); if(!btn)return;
    btn.addEventListener('click',function(){
      var f=document.createElement('iframe');
      f.src='https://www.youtube-nocookie.com/embed/'+v.dataset.id+'?autoplay=1&start='+(v.dataset.start||0)+'&rel=0';
      f.title=v.dataset.title||'Video (YouTube)';
      f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen=true;
      v.textContent=''; v.appendChild(f);
    });
  });

  /* ---- looping clips play only while visible ---- */
  (function(){
    var vs=[].slice.call(document.querySelectorAll('video[data-loop]'));
    if(!vs.length)return;
    if(reduce||!('IntersectionObserver' in window)){vs.forEach(function(v){v.controls=true;});return;}
    var io=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){var p=v.play();if(p&&p.catch)p.catch(function(){v.controls=true;});}else{v.pause();}});},{threshold:.35});
    vs.forEach(function(v){io.observe(v);});
  })();

  /* ---- home: track tabs and tool filter ---- */
  (function(){
    var grid=document.getElementById('grid'); if(!grid)return;
    var cards=[].slice.call(grid.querySelectorAll('.card'));
    var tabs=[].slice.call(document.querySelectorAll('.tabs button'));
    var bar=document.getElementById('fbar'), count=document.getElementById('fcount'), clear=document.getElementById('fclear'), hint=document.getElementById('tool-hint');
    var items=cards.map(function(c){return {el:c,tags:(c.dataset.tags||'').toLowerCase().split('|').filter(Boolean)};});
    function keyOf(t){t=t.trim().toLowerCase();if(t.indexOf('unreal engine')===0)return 'unreal engine';if(t==='profiling and optimization')return 'optimization';return t;}
    function has(tags,key){return tags.some(function(t){return keyOf(t)===key;});}
    var active=null, buttons=[];

    function setTab(track){
      tabs.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.track===track?'true':'false');});
      cards.forEach(function(c){c.hidden=!(track==='all'||c.dataset.track===track);});
    }
    tabs.forEach(function(b){
      var n=b.dataset.track==='all'?cards.length:cards.filter(function(c){return c.dataset.track===b.dataset.track;}).length;
      var s=document.createElement('span');s.className='n';s.textContent=n;b.appendChild(s);
      b.addEventListener('click',function(){off();setTab(b.dataset.track);});
    });

    [].forEach.call(document.querySelectorAll('.tools-g .chips li'),function(li){
      var label=li.textContent.trim(), key=keyOf(label);
      var n=items.filter(function(it){return has(it.tags,key);}).length;
      if(!n)return;
      var b=document.createElement('button');b.type='button';b.textContent=label;b.setAttribute('aria-pressed','false');b.dataset.key=key;
      li.textContent='';li.className='can';li.appendChild(b);buttons.push(b);
      b.addEventListener('click',function(){active===key?off():on(key,label);});
    });
    if(buttons.length&&hint)hint.hidden=false;

    function on(key,label){
      active=key;setTab('all');
      var n=0;
      items.forEach(function(it){var m=has(it.tags,key);if(m)n++;it.el.classList.toggle('dim',!m);});
      buttons.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.key===key?'true':'false');});
      count.textContent=label+': '+n+(n===1?' project':' projects');
      bar.hidden=false;
      var t=document.getElementById('work');if(t)t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
    }
    function off(){
      active=null;bar.hidden=true;
      items.forEach(function(it){it.el.classList.remove('dim');});
      buttons.forEach(function(b){b.setAttribute('aria-pressed','false');});
    }
    clear.addEventListener('click',off);
    document.addEventListener('keydown',function(e){var L=document.getElementById('lb');if(e.key==='Escape'&&active&&(!L||L.hidden))off();});
  })();

  /* ---- enlarge images and videos ---- */
  (function(){
    var scope=document.querySelector('.proj');
    if(!scope)return;
    var items=[];
    function capOf(el){
      var f=el.closest('figure');var c=f&&f.querySelector('figcaption');
      return c?c.textContent.trim():(el.getAttribute('alt')||el.getAttribute('aria-label')||'');
    }
    [].forEach.call(scope.querySelectorAll('.job img, .job video'),function(el){
      var it={el:el,cap:capOf(el)};
      if(el.tagName==='IMG'){it.type='img';it.src=el.currentSrc||el.src;it.alt=el.alt;}
      else{var s=el.querySelector('source');it.type='video';it.src=s?s.src:el.src;it.poster=el.getAttribute('poster')||'';}
      el.dataset.zoom='1';
      var idx=items.push(it)-1;
      var open=function(e){if(e&&e.preventDefault)e.preventDefault();show(idx,el);};
      if(it.type==='img'){
        el.tabIndex=0;el.setAttribute('role','button');el.setAttribute('aria-label','Enlarge image: '+(it.alt||it.cap));
        el.addEventListener('click',open);
        el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' ')open(e);});
      }else{
        if(el.hasAttribute('controls')){
          var wrap=el.parentNode;
          var b=document.createElement('button');b.type='button';b.className='enl';b.textContent='Enlarge';b.setAttribute('aria-label','Enlarge video');
          wrap.appendChild(b);b.addEventListener('click',function(){el.pause();show(idx,b);});
          el.removeAttribute('data-zoom');
        }else{
          el.tabIndex=0;el.setAttribute('role','button');el.setAttribute('aria-label','Enlarge video: '+it.cap);
          el.addEventListener('click',open);
          el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' ')open(e);});
        }
      }
    });
    if(!items.length)return;

    var lb=document.createElement('div');lb.className='lb';lb.id='lb';lb.hidden=true;lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Enlarged view');
    lb.innerHTML='<span class="lb-count" aria-hidden="true"></span><button type="button" class="lb-b lb-x" aria-label="Close">&times;</button><button type="button" class="lb-b lb-p" aria-label="Previous">&lsaquo;</button><button type="button" class="lb-b lb-n" aria-label="Next">&rsaquo;</button><div class="lb-stage"></div><p class="lb-cap" aria-live="polite"></p>';
    document.body.appendChild(lb);
    var stage=lb.querySelector('.lb-stage'), cap=lb.querySelector('.lb-cap'), cnt=lb.querySelector('.lb-count'),
        bx=lb.querySelector('.lb-x'), bp=lb.querySelector('.lb-p'), bn=lb.querySelector('.lb-n');
    var cur=0, opener=null;
    if(items.length<2){bp.hidden=true;bn.hidden=true;}

    function render(i){
      cur=(i+items.length)%items.length;
      var it=items[cur];
      stage.className='lb-stage';stage.scrollTop=0;stage.scrollLeft=0;
      stage.textContent='';
      var m;
      if(it.type==='img'){
        m=document.createElement('img');m.src=it.src;m.alt=it.alt||'';m.draggable=false;
        m.addEventListener('click',function(){stage.classList.toggle('zoom');});
      }else{
        m=document.createElement('video');m.src=it.src;if(it.poster)m.poster=it.poster;
        m.controls=true;m.autoplay=true;m.loop=true;m.muted=true;m.playsInline=true;
        m.setAttribute('controlsList','nodownload noremoteplayback');m.setAttribute('disablePictureInPicture','');
      }
      stage.appendChild(m);
      cap.textContent=it.cap;
      cnt.textContent=items.length>1?(cur+1)+' / '+items.length:'';
    }
    function show(i,from){
      opener=from||null;render(i);lb.hidden=false;document.body.classList.add('lb-open');bx.focus();
    }
    function close(){
      lb.hidden=true;document.body.classList.remove('lb-open');
      var v=stage.querySelector('video');if(v)v.pause();
      stage.textContent='';
      if(opener&&opener.focus)opener.focus();
    }
    bx.addEventListener('click',close);
    bp.addEventListener('click',function(){render(cur-1);});
    bn.addEventListener('click',function(){render(cur+1);});
    lb.addEventListener('click',function(e){if(e.target===lb||e.target===stage)close();});
    document.addEventListener('keydown',function(e){
      if(lb.hidden)return;
      if(e.key==='Escape'){close();}
      else if(e.key==='ArrowLeft'&&items.length>1){render(cur-1);}
      else if(e.key==='ArrowRight'&&items.length>1){render(cur+1);}
      else if(e.key==='Tab'){
        var f=[].filter.call(lb.querySelectorAll('button, video'),function(x){return !x.hidden;});
        if(!f.length)return;
        var first=f[0], last=f[f.length-1];
        if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
        else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
      }
    });
  })();
})();
