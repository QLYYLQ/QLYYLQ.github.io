(() => {
  const lab=document.querySelector('.tc-lab');
  if(!lab)return;
  const links=[...lab.querySelectorAll('nav a')];
  const panels=links.map(a=>document.getElementById(a.hash.slice(1)));
  function select(n) {
    panels.forEach((panel,i)=>{
      panel.hidden=i!==n;
      if(i===n)links[i].setAttribute('aria-current','true');
      else links[i].removeAttribute('aria-current');
    });
    // Prepare the other camera views only once a product has been selected.
    panels[n].querySelectorAll('.tc-art img[loading="lazy"]').forEach(img=>img.loading='eager');
    panels[n].dispatchEvent(new Event('viewchange'));
  }
  function jump(init) {
    const proof=/^#(basis|compare)-/.test(location.hash) && document.getElementById(location.hash.slice(1));
    const idx=links.findIndex(a=>a.hash===location.hash.replace(/^#(basis|compare)-/,'#design-'));
    if(idx>=0){
      select(idx);
      if(proof && proof.classList.contains('tc-compare')){
        const ref=panels[idx].querySelector('[data-series="ref"]');
        if(ref.getAttribute('aria-pressed')==='false')ref.click();
      }
      if(proof?.tagName==='DETAILS') proof.open=true;
      requestAnimationFrame(()=>(proof||lab).scrollIntoView({behavior:'instant'}));
    }else if(init)select(0);
  }
  links.forEach((a,i)=>a.addEventListener('click',e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault();select(i);history.replaceState(null,'',a.hash);
  }));
  for(const panel of panels) {
    const all=s=>[...panel.querySelectorAll(s)];
    const hand=panel.id==='design-hand',wrist=panel.id==='design-wrist';
    const views=all('.tc-views button');
    const art=all('.tc-art');
    function change(i) {
      panel.dataset.view=i;
      views.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
      for(const box of art){
        [...box.querySelectorAll('img,.tc-time')].forEach((el,j)=>el.hidden=i!==j);
        if (!hand && !wrist) box.setAttribute('aria-label',box.closest('figure').querySelector('.tc-key').textContent+
          ' · '+views[i].textContent+'，切换至'+views[(i+1)%views.length].textContent);
      }
      all('[data-view]').forEach(el=>el.hidden=Number(el.dataset.view)!==i);
      const key=panel.querySelector('.tc-scale');
      if(key)key.hidden=i===2;
      panel.dispatchEvent(new Event('viewchange'));
    }
    views.forEach((b,i)=>b.onclick=()=>change(i));
    if(!hand)panel.querySelector('.tc-views').hidden=false;
    for(const box of art){
      if (hand || wrist) continue;
      box.setAttribute('role','button');box.tabIndex=0;
      box.onclick=()=>change((Number(panel.dataset.view)+1)%views.length);
      box.onkeydown=e=>{
        if(e.key==='Enter'||e.key===' '){e.preventDefault();if(!e.repeat)box.click()}
      };
    }
    change(0);
    const buttons=all('[data-series]');
    buttons.forEach(button=>{
      const tag=button.dataset.series;
      button.addEventListener('click',()=>{
        const willHide=button.getAttribute('aria-pressed')==='true';
        if(willHide && buttons.filter(b=>b.getAttribute('aria-pressed')==='true').length===1)return;
        button.setAttribute('aria-pressed',String(!willHide));
        all('[data-line="'+tag+'"]').forEach(el=>el.toggleAttribute('hidden',willHide));
        if(!willHide){
          const trace=panel.querySelector('svg [data-line="'+tag+'"]');
          trace.parentNode.append(trace);
          const table=panel.querySelector('.tc-scroll');
          const th=table.querySelector('th[data-line="'+tag+'"]');
          const col=th.getBoundingClientRect(),box=table.getBoundingClientRect();
          if(col.right>box.right)table.scrollLeft+=col.right-box.right;
          if(col.left<box.left)table.scrollLeft=0;
        }
      });
    });
    all('.tc-part-switch').forEach(b=>{
      const other=b.nextElementSibling;
      b.onclick=()=>{
        const current=[...b.children];
        b.replaceChildren(...other.children);
        other.replaceChildren(...current);
      };
    });
    const metrics=all('[data-metric]');
    function focus(i) {
      metrics.forEach((b,j)=>{
        b.setAttribute('aria-pressed',String(i===j));
        b.closest('tr').classList.toggle('tc-current',i===j);
      });
      all('[data-explain]').forEach((p,j)=>p.hidden=i!==j);
      all('[data-ray]').forEach((node,j)=>node.classList.toggle('tc-active',i===j));
    }
    metrics.forEach((b,i)=>b.closest('tr').onclick=()=>focus(i));
    all('[data-ray]').forEach((node,i)=>node.onclick=()=>focus(i));
    const initial=metrics.findIndex(b=>b.hasAttribute('data-initial'));
    focus(initial<0?0:initial);
    if(hand || wrist){
      const lazy=new IntersectionObserver(([e])=>{
        if(!e.isIntersecting)return;
        lazy.disconnect();
        const setup=hand ? import('./taste-hands.js?poses').then(mod=>mod.pair(panel))
                         : import('./taste-wrist.js').then(mod=>mod.wrists(panel));
        setup.catch(()=>{}); // Keep the static STEP views on unsupported devices.
      },{rootMargin:'280px'});
      lazy.observe(panel);
    }
  }
  jump(true);
  window.addEventListener('hashchange',()=>jump(false));
})();
