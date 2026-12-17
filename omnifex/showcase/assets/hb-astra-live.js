import {buildPanel,bindRange,between,orbit} from './hb-controls.js';
import {renderer} from './hb-scene.js?v=2';

const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const ease=t=>t*t*(3-2*t);
const roots=['小指','无名指','中指'];
const viewAngles={cover:[-.49,.56],full:[-.49,.56],inside:[-.53,.68],gears:[-.26,.24],slot:[0,0]};
const labels={
  cover:'拖背景旋转 · 上下拖手指试握',
  full:'拖背景旋转 · 上下拖手指试握',
  inside:'金色摇臂推动蓝色推杆',
  gears:'深绿齿条带动浅绿齿轮',
  slot:'对齐蓝色长槽，看金色销上下滑动'
};
const isGear=name=>name.startsWith('rack_')||name.startsWith('sector_');
export function cameraFor(view){
  const [yaw,pitch]=viewAngles[view];
  const filter=n=>{
    if(view==='slot')return n.startsWith('slot_');
    if(n.startsWith('slot_'))return false;
    if(view==='gears')return isGear(n)&&n.endsWith('_little');
    if(view==='inside')return isGear(n)||/^(servo|stud|cap|fork|push|key|link|pin_|guide_pin)/.test(n);
    return true;
  };
  return {view,yaw,pitch,filter,pan:[0,0],zoom:1};
}

async function request(path,kind){
  const res=await fetch(path);
  if(!res.ok)throw Error(path+' '+res.status);
  return res[kind]();
}

// Keep the two views in lockstep. Each path follows the intersection of
// the original palm and pin solids with their common axial plane.
function sections(data){
  const host=document.querySelector('#astra-pin');
  const panel=document.createElement('div');
  panel.className='live-hand astra-cut';
  const outline=parts=>parts.map(pts=>'M'+pts.map(p=>p.join(' ')).join('L')+'Z').join('');
  const wall=outline(data.palm),shaft=outline(data.pin);
  panel.innerHTML=`
    <div class="astra-cuts">
      ${['竖直往上拔','沿销轴拔'].map((name,i)=>`<div>
        <strong>${name}</strong>
        <svg viewBox="-6 -16 18 19" role="img" aria-label="${name}，销与掌壁的纵剖面">
          <defs>
            <path id="wall-${i}" d="${wall}" fill-rule="evenodd" clip-rule="evenodd"/>
            <clipPath id="inside-${i}"><use href="#wall-${i}" clip-rule="evenodd"/></clipPath>
            <path id="stem-${i}" d="${shaft}" fill-rule="evenodd"/>
          </defs>
          <use href="#wall-${i}" fill="#bdcbd1" stroke="#556e7a" stroke-width=".065"/>
          <use href="#stem-${i}" fill="none" stroke="#635a4b" stroke-width=".085" stroke-dasharray=".22 .17"/>
          <path d="M-.7 1.4L7.4 -14.8" stroke="#556e7a" stroke-dasharray=".25 .22" stroke-width=".07"/>
          <use class="moved" href="#stem-${i}" fill="#de963d" stroke="#86430e" stroke-width=".075"/>
          <g clip-path="url(#inside-${i})"><use class="moved" href="#stem-${i}" fill="#bf271a"/></g>
        </svg>
        <span></span>
      </div>`).join('')}
    </div>
    <div class="live-transport">
      <button type="button" class="live-play">试拔</button>
      <input type="range" class="astra-depth" min="0" max="3" value="3" step=".01" aria-label="导向销移动距离，毫米">
      <output>3.00 mm</output>
      <button type="button" class="live-reset">复位</button>
    </div>
    <div class="astra-note">虚线是销的起点，红色是销撞进孔壁的部分。</div>`;
  const parts=[...panel.querySelectorAll('.astra-cuts > div')].map(el=>({
    pins:el.querySelectorAll('.moved'),msg:el.querySelector('span')
  }));
  const button=panel.querySelector('button'),range=panel.querySelector('input'),out=panel.querySelector('output');
  let id=0;
  function display(distance){
    const d=Number(distance.toFixed(2));
    for(let i=0;i<2;i++){
      const {pins,msg}=parts[i];
      const k=i?d/Math.sqrt(5):0;
      for(const pin of pins)pin.setAttribute('transform','translate('+k+' '+(i?-2*k:-d)+')');
      const sample=data.overlap.find(v=>v.move_mm===d);
      // Report overlap volume only at a measured displacement. Other
      // positions show the exact geometric section drawn just above.
      const text=!d?'起点':i?'无重叠':sample&&d===3?'重叠 '+sample.vertical.toFixed(2)+' mm³':'竖直移动';
      if(msg.textContent!==text)msg.textContent=text;
    }
    range.value=d;
    out.textContent=d.toFixed(2)+' mm';
  }
  function stop(){
    cancelAnimationFrame(id);id=0;
    button.textContent=+range.value===3?'重播':+range.value?'继续':'试拔';
  }
  button.onclick=()=>{
    if(id){stop();return}
    const start=performance.now(),from=+range.value===3?0:+range.value;
    button.textContent='暂停';
    const tick=now=>{
      const t=Math.max(0,Math.min(1,(now-start)/((3-from)*650)));
      display(from+(3-from)*ease(t));
      if(t<1)id=requestAnimationFrame(tick);else stop();
    };
    id=requestAnimationFrame(tick);
  };
  range.oninput=()=>{display(+range.value);stop()};
  panel.querySelector('.live-reset').onclick=()=>{display(0);stop()};
  display(3);button.textContent='试拔';
  host.prepend(panel);host.dataset.up='true';
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&id)stop()});
  new IntersectionObserver(([entry])=>{if(!entry.isIntersecting&&id)stop()}).observe(host);
}

export function astraPose(data,amount,blocked=0){
  const fingerAngle=i=>blocked===i+1?0:amount;
  const at=(samples,f)=>between(samples[Math.floor(f)],samples[Math.ceil(f)],f%1);
  const path=data.paths[blocked],lo=path[Math.floor(amount)],hi=path[Math.ceil(amount)],frac=amount%1;
  const put=(group,m)=>{for(const name of data.groups[group])transforms[name]=m};
  const transforms={};
  for(const group of ['servo','bar','first','second'])put(group,between(lo[group],hi[group],frac));
  transforms.slot_pin=transforms.pin_horn;transforms.slot_fork=transforms.fork;
  const angles=data.angles.map((name,i)=>{
    const f=fingerAngle(i);
    for(const role of ['phal','cover','tip']){
      const key=name+'_'+role;put(key,at(data.fingers[key],f));
    }
    put(name+'_rack',at(data.rack,f));
    return f;
  });
  return {angles,transforms,lo,hi,frac};
}

async function setup(host){
  const data=await request('assets/hb-astra-live.json','json');
  sections(data.profile);
  const box=buildPanel(false,true);
  const find=selector=>box.querySelector(selector);
  const canvas=find('canvas');
  const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false});
  if(!gl)return;
  const bytes=await request('assets/img/cases/hb-astra-live.glb','arrayBuffer');
  const scene=renderer(canvas,gl,bytes);
  const range=find('.live-range'),play=find('.live-play'),angle=find('.live-angle');
  const meter=document.querySelector('.astra-values'),cells=meter.querySelectorAll('b');
  const views=box.querySelectorAll('[data-view]'),stops=box.querySelectorAll('[data-stop]');
  let camera=cameraFor('cover'),amount=reduced.matches?40:0,blocked=0,active=true;
  let pending=0,anim=0,plan=null,started=false;
  const select=(buttons,k,v)=>buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset[k]===String(v)));
  const updateText=(el,v)=>{if(el.textContent!==v)el.textContent=v};

  function render(){
    pending=0;
    if(!active)return;
    const {angles,transforms,lo,hi,frac}=astraPose(data,amount,blocked);
    // The fork supplies the local reference frame in the cutaway.
    if(camera.view==='slot'){
      camera.origin=data.pin.map((v,i)=>v+transforms.fork[i+4]+[0,.16,.32][i]);
      camera.scale=7.5;
    }else if(camera.view==='gears'){
      camera.origin=[26,-102,4.2];camera.scale=32;
    }else if(camera.view==='inside'){
      camera.origin=[10,-90,5];camera.scale=86;
    }
    scene.draw(angles,transforms,camera);
    const value=Math.round(amount)+'°';
    range.value=amount;range.setAttribute('aria-valuetext',value);
    updateText(angle,value);
    angles.forEach((v,i)=>updateText(cells[i],Math.round(v)+'°'));
    updateText(cells[3],(lo.slide+(hi.slide-lo.slide)*frac).toFixed(2)+' mm');
  }
  function draw(){if(!pending)pending=requestAnimationFrame(render)}
  function showView(view){
    camera=cameraFor(view);select(views,'view',view);box.dataset.view=view;
    find('.live-help').textContent=labels[view];draw();
  }
  function adjust(k){
    if(k==='reset')return showView(camera.view);
    camera.zoom=Math.max(.57,Math.min(3.7,camera.zoom*(k==='plus'?1.23:1/1.23)));
    draw();
  }
  function setStop(index){blocked=index;select(stops,'stop',index)}
  function stop(){
    cancelAnimationFrame(anim);anim=0;plan=null;play.textContent='演示';
  }
  function takeOver(){started=true;if(plan)stop()}
  function pause(){
    if(!anim)return;
    cancelAnimationFrame(anim);anim=0;plan.elapsed=performance.now()-plan.start;play.textContent='继续';
  }
  function tick(now){
    if(!active||!plan)return;
    const [end,ms,mode]=plan.steps[0];
    if(mode!==undefined&&blocked!==mode)setStop(mode);
    const t=Math.max(0,Math.min(1,(now-plan.start)/ms));
    amount=plan.from+(end-plan.from)*ease(t);
    if(pending)cancelAnimationFrame(pending);
    render();
    if(t===1){
      plan.steps.shift();if(!plan.steps.length){stop();return}
      plan.start=now;plan.from=end;
    }
    anim=requestAnimationFrame(tick);
  }
  function start(steps){
    stop();started=true;
    plan={steps,from:amount,start:performance.now()};
    play.textContent='暂停';anim=requestAnimationFrame(tick);
  }
  function demo(){
    const steps=amount?[[0,Math.max(260,amount*12)]]:[];
    steps.push([80,2100]);start(steps);
  }
  play.onclick=()=>{
    if(anim)return pause();
    if(!plan)return demo();
    play.textContent='暂停';plan.start=performance.now()-plan.elapsed;anim=requestAnimationFrame(tick);
  };
  function move(v){takeOver();amount=v;draw()}
  bindRange(range,move,move);
  for(const btn of views)btn.onclick=()=>{started=true;showView(btn.dataset.view)};
  for(const btn of stops)btn.onclick=()=>{
    takeOver();const mode=+btn.dataset.stop;
    if(reduced.matches){setStop(mode);move(80);return}
    start([...(amount?[[0,Math.max(280,amount*10)]]:[]),[80,1600,mode]]);
  };
  for(const btn of box.querySelectorAll('[data-camera]'))btn.onclick=()=>adjust(btn.dataset.camera);
  find('.live-reset').onclick=()=>{takeOver();setStop(0);amount=0;showView('cover')};
  orbit({canvas,stage:scene,view:()=>camera,adjust,redraw:draw,play,
    interact:()=>{started=true},begin:takeOver,angle:()=>amount,
    single:(i,v)=>{if(blocked!==i+1)move(v)},release:()=>{}});
  function fallback(){
    stop();active=false;box.remove();delete host.dataset.up;meter.hidden=true;
  }
  canvas.addEventListener('webglcontextlost',fallback);
  host.prepend(box);host.dataset.up='true';meter.hidden=false;
  try{
    setStop(0);select(views,'view','cover');play.textContent='演示';render();
    if(gl.getError()!==gl.NO_ERROR)throw Error('Astra WebGL initialization failed');
  }catch(e){fallback();throw e}
  new ResizeObserver(draw).observe(canvas);
  new IntersectionObserver(([entry])=>{
    if(!entry.isIntersecting)pause();
    else if(!started&&entry.intersectionRatio>=.42&&!reduced.matches)demo();
  },{threshold:[0,.42]}).observe(canvas);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
}
const host=document.querySelector('#astra-model');
if(host){
  const lazy=new IntersectionObserver(([entry])=>{
    if(!entry.isIntersecting)return;
    lazy.disconnect();
    setup(host).catch(e=>console.warn('保留 Astra 交卷的静态图。',e.message));
  },{rootMargin:'820px'});
  lazy.observe(host);
}
