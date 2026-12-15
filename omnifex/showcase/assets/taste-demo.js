(() => {
  'use strict';
  const root=document.querySelector('.td-demo');
  if(!root)return;
  const all=s=>Array.from(root.querySelectorAll(s));
  const slides=all('.td-slide'), topics=all('[data-topic]'), groups=all('[data-group]');
  const indexOfHash=()=>slides.findIndex(s=>'#'+s.id===location.hash);
  let current=0;
  function select(i,remember=false){
    current=(i+slides.length)%slides.length;
    const active=topics[current].dataset.topic;
    slides.forEach((slide,j)=>{slide.hidden=current!==j});
    groups.forEach(g=>g.setAttribute('aria-pressed',String(g.dataset.group===active)));
    topics.forEach((a,j)=>{
      a.hidden=a.dataset.topic!==active;
      if(j===current)a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    });
    root.querySelector('.td-paging output').value=(current+1)+' / '+slides.length;
    if(remember)history.replaceState(null,'','#'+slides[current].id);
  }
  function jump(){
    const i=indexOfHash();
    if(i<0&&location.hash!=='#demo'&&location.hash!=='#overview')return;
    select(Math.max(i,0));
    if(i>=0)root.scrollIntoView({block:'start',behavior:'instant'});
  }
  root.classList.add('td-ready');
  select(Math.max(indexOfHash(),0));
  if(indexOfHash()>=0)requestAnimationFrame(jump);
  groups.forEach(g=>g.addEventListener('click',()=>select(topics.findIndex(a=>a.dataset.topic===g.dataset.group),true)));
  topics.forEach((a,i)=>a.addEventListener('click',ev=>{
    if(ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;
    ev.preventDefault();select(i,true);
  }));
  all('[data-step]').forEach(b=>b.addEventListener('click',()=>select(current+Number(b.dataset.step),true)));
  window.addEventListener('hashchange',jump);
  const form=document.querySelector('.td-find');
  if(!form)return;
  const families=[...document.querySelectorAll('.td-family')];
  form.hidden=false;
  function filter(){
    const search=form.querySelector('input').value.trim().toLowerCase();
    const kind=form.querySelector('select').value;
    let total=0;
    for(const d of families){
      let n=0;
      const label=d.querySelector('summary').firstChild.textContent;
      for(const row of d.querySelectorAll('.td-row')){
        const matches=kind==='all'||row.dataset.role===kind||(kind==='new'&&row.dataset.new==='1');
        row.hidden=!(matches&&(label+row.textContent).toLowerCase().includes(search));
        if(!row.hidden)n++;
      }
      d.hidden=!n;
      d.open=!!n&&(!!search||kind!=='all');
      d.querySelector('summary span').textContent=n+' 项';
      total+=n;
    }
    form.querySelector('output').value=total?total+' 项':'没有匹配项';
  }
  form.addEventListener('submit',e=>e.preventDefault());
  form.addEventListener('input',filter);
  form.addEventListener('reset',()=>requestAnimationFrame(filter));
})();
