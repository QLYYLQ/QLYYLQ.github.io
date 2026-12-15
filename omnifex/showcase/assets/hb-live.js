import {renderer,point} from './hb-scene.js';
import {paths} from './hb-cords.js';

const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const rounded=a=>a.map(v=>10*Math.round(v/10));
const ease=t=>t*t*(3-2*t);
const labels=['小指','无名指','中指'];
const colors=['#ae501b','#147455','#3265a8'];
const presets=[[80,80,80],[0,80,80],[80,0,80],[80,80,0]];
const views={cover:[-.48,.48,1],full:[-.55,.58,1],inside:[-.63,.64,1],drive:[-.40,.54,1],side:[0,.02,.98]};
const atHome=()=>({yaw:views.cover[0],pitch:views.cover[1],zoom:1,view:'cover',pan:[0,0]});
const same=(a,b)=>a.every((v,i)=>v===b[i]);
const reduce=matchMedia('(prefers-reduced-motion: reduce)');

// Carry each part's hinge into world space before blending. An interpolated
// translation about the assembly's global origin would pull the pins apart.
function mechanism(data){
  const lookup=new Map([...data.poses,...data.extra].map(row=>[row.deg.join(),row]));
  const original=new Set(data.poses.map(row=>row.deg.join()));
  const phalanges=Object.keys(data.motion).map(k=>[k,data.fingers.indexOf(k.split('_')[0])]);
  if(lookup.size!==729||phalanges.length!==15)throw Error('missing motion frames');
  function transforms(angles){
    const result={...data.fixed};
    for(const [part,i] of phalanges)result[part]=data.motion[part][angles[i]];
    const exact=lookup.get(angles.join());
    if(exact)return Object.assign(result,exact.parts);
    let corners=[{idx:[],weight:1}];
    for(const v of angles){
      const a=Math.floor(v/10)*10,f=(v-a)/10;
      corners=corners.flatMap(({idx,weight})=>f?[
        {idx:[...idx,a],weight:weight*(1-f)},{idx:[...idx,a+10],weight:weight*f}
      ]:[{idx:[...idx,a],weight}]);
    }
    for(const c of corners)c.parts=lookup.get(c.idx.join()).parts;
    for(const [part,pivot] of Object.entries(data.pivots)){
      const q=[0,0,0,0,0,0,0],p=[0,0,0],ref=corners[0].parts[part];
      for(const {weight,parts} of corners){
        const v=parts[part],pt=point(v,pivot);
        const f=(v[0]*ref[0]+v[1]*ref[1]+v[2]*ref[2]+v[3]*ref[3]<0?-1:1)*weight;
        for(let i=0;i<4;i++)q[i]+=f*v[i];
        for(let i=0;i<3;i++)p[i]+=weight*pt[i];
      }
      const length=Math.hypot(...q);
      for(let i=0;i<4;i++)q[i]/=length;
      const rotated=point(q,pivot);
      for(let i=0;i<3;i++)q[i+4]=p[i]-rotated[i];
      result[part]=q;
    }
    return result;
  }
  return {transforms,lookup,original};
}

function buildPanel(mini){
  const div=document.createElement('div');
  div.className='live-hand'+(mini?' live-compact':'');
  const viewNames={cover:'拆背盖',full:'整手',inside:'看传动',drive:'看杠杆',side:'侧面'};
  div.innerHTML=`
    <div class="live-stage">
      <canvas tabindex="0" role="img" aria-label="Opus 义手三维模型。拖动背景或用方向键旋转，加减键缩放，Home 恢复视角。向下拖动彩色手指使它弯曲。"></canvas>
      <div class="live-mark">HACKberry　/　Opus 5.5</div>
      <div class="live-tools">
        <button type="button" data-camera="plus" title="放大" aria-label="放大义手">+</button>
        <button type="button" data-camera="minus" title="缩小" aria-label="缩小义手">−</button>
        <button type="button" data-camera="reset" title="恢复视角" aria-label="恢复视角">↺</button>
      </div>
      <span class="live-help">拖背景旋转 · 上下拖彩色手指</span>
      <a hidden class="live-pin" title="查看销孔应力" href="${mini?'case-dexterous.html':''}#measured" aria-label="打开销孔应力图"></a>
    </div>
    <div class="live-views" role="group" aria-label="三维视角">${Object.keys(viewNames).map(k=>'<button type="button" data-view="'+k+'">'+viewNames[k]+'</button>').join('')}</div>
    <div class="live-transport">
      <button type="button" class="live-play">播放</button>
      <input class="live-range" type="range" min="0" max="80" step="10" value="80" aria-label="控制未被挡住的手指弯曲角度">
      <span class="live-angle"></span>
      <button type="button" class="live-reset">复位</button>
    </div>
    <div class="live-stops" role="group" aria-label="选择哪根手指先碰到物体">
      ${['一起握','挡小指','挡无名指','挡中指'].map((s,i)=>'<button type="button" data-stop="'+i+'">'+s+'</button>').join('')}
    </div>
    ${mini?'<div class="live-foot"><span></span><a href="case-dexterous.html#start">看哪里会断 →</a></div>':''}`;
  return div;
}

function controls(){
  return `<div class="live-heading"><span>指根转角</span><span>净力矩 · N·mm</span></div>
    ${labels.map((name,i)=>`<label style="--digit:${colors[i]}"><span>${name}</span>
        <input type="range" aria-label="${name}指根转角" min="0" max="80" step="10">
        <span class="live-deg"></span><b></b></label>`).join('')}
    <div class="live-result"><span></span><b></b></div>
    <p class="live-detail"></p>`;
}

async function load(host){
  const mini=host.dataset.hand==='home';
  const box=buildPanel(mini),find=s=>box.querySelector(s),all=s=>[...box.querySelectorAll(s)];
  const canvas=find('canvas');
  const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false});
  if(!gl)return;
  const request=async(path,method)=>{
    const res=await fetch(path);
    if(!res.ok)throw Error(res.status+' '+path);
    return res[method]();
  };
  const [data,bytes]=await Promise.all([request('assets/hb-live-poses.json','json'),request('assets/img/cases/hb-live.glb','arrayBuffer')]);
  const {transforms,lookup,original}=mechanism(data);
  const stage=renderer(canvas,gl,bytes,t=>paths(data,t));
  let angles=[0,80,80],camera=atHome(),stop=1;
  let show=null,frame=0,visible=false,hasActed=false,ready=true,resetFrame=0;
  const readout=document.getElementById('live-force');
  if(readout)readout.innerHTML=controls();
  const rows=readout?[...readout.querySelectorAll('label')]:[];
  const play=find('.live-play'),range=find('.live-range'),pin=find('.live-pin');
  const gripAt=value=>labels.map((_,i)=>i===stop-1?0:value);
  const place=()=>all('[data-view]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.view===camera.view));
  const pressed=()=>all('[data-stop]').forEach(el=>el.setAttribute('aria-pressed',+el.dataset.stop===stop));
  function update(){
    const key=angles.join(),entry=lookup.get(key),ratio=entry?.ratio;
    const official=original.has(key),max=Math.max(...angles);
    range.value=max;
    const free=angles.filter((_,i)=>i!==stop-1);
    const custom=!free.every(v=>v===max)||(stop>0&&angles[stop-1]!==0);
    range.setAttribute('aria-valuetext',custom?'手指角度不同':max+' 度');
    find('.live-angle').textContent=custom?'分指':max+'°';
    rows.forEach((row,i)=>{
      const el=row.querySelector('input');
      el.value=angles[i];el.setAttribute('aria-valuetext',angles[i]+' 度');
      row.querySelector('.live-deg').textContent=angles[i]+'°';
      row.querySelector('b').textContent=entry?entry.net[i].toFixed(2):'—';
    });
    const exactText=official?'评分用的姿势':'补算，未计分';
    const value=entry?ratio.toFixed(Math.abs(ratio-1.3)<.005?3:2)+' 倍':'—';
    if(readout){
      readout.querySelector('.live-result span').textContent='最大与最小力矩之比';
      const score=readout.querySelector('.live-result b');
      score.textContent=value;
      score.className=entry?(ratio>1.3?'live-bad':'live-good'):'';
      const more=readout.querySelector('.live-detail');
      more.textContent=!entry?'两档之间的动作是插值演示。停在刻度上，就能看到每根手指分到的力矩。':exactText+' · '+(key==='0,80,80'?
        '小指被挡住，另外两指各分到它约三成的力矩，差距超过了 1.30 倍的上限。':
        (ratio>1.3?'受力差距超过 1.30 倍的上限。':'这个姿势的比值在 1.30 倍以内。')+' C6 按 27 个指定姿势中的最大值判分。');
    }else{
      find('.live-foot span').textContent=entry?(official?'力矩比 ':'补算 · 力矩比 ')+value+' / 上限 1.30':'转角 '+angles.join('° / ')+'°';
    }
    pressed();
  }
  let lastKey='',pose;
  function render(){
    if(!ready)return;
    const key=angles.join();
    if(key!==lastKey){pose=transforms(angles);lastKey=key}
    const xy=stage.draw(angles,pose,camera);
    const mark=xy&&camera.view==='drive'&&xy.every(v=>v>4&&v<96);
    pin.hidden=!mark;
    if(mark){pin.style.left=xy[0]+'%';pin.style.top=xy[1]+'%'}
  }
  function redraw(){
    if(resetFrame)return;
    resetFrame=requestAnimationFrame(()=>{resetFrame=0;render()});
  }
  function cameraView(view){
    const [yaw,pitch,zoom]=views[view];
    camera={yaw,pitch,zoom,view,pan:[0,0]};
    find('.live-help').textContent=view==='drive'?'点红圈看堵转应力 · 拖动旋转':'拖背景旋转 · 上下拖彩色手指';
    place();redraw();
  }
  function stopAnimation(){
    cancelAnimationFrame(frame);frame=0;show=null;
    play.textContent='演示';play.setAttribute('aria-label','播放张开再握紧的动作');
  }
  function changePosition(deg){
    angles=deg.map(x=>clamp(Math.round(x),0,80));
    update();redraw();
  }
  function animate(now){
    if(!show||show.paused||!ready)return;
    const seg=show.segments[0],t=clamp((now-show.start)/seg.ms,0,1);
    changePosition(seg.end.map((v,i)=>show.from[i]+(v-show.from[i])*ease(t)));
    if(t===1){
      show.segments.shift();
      if(!show.segments.length){stopAnimation();return}
      show.start=now;show.from=angles.slice();
    }
    frame=requestAnimationFrame(animate);
  }
  function start(segments){
    stopAnimation();
    show={start:performance.now(),from:angles.slice(),segments};
    play.textContent='暂停';play.setAttribute('aria-label','暂停动作');
    frame=requestAnimationFrame(animate);
  }
  function demo(){
    const segments=[];
    if(angles.some(v=>v))segments.push({end:[0,0,0],ms:940},{end:[0,0,0],ms:280});
    segments.push({end:gripAt(40),ms:800},{end:gripAt(40),ms:480},{end:gripAt(80),ms:800});
    start(segments);
  }
  function pause(){
    if(!show)return;
    changePosition(rounded(angles));show.paused=true;show.elapsed=performance.now()-show.start;cancelAnimationFrame(frame);frame=0;
    play.textContent='继续';play.setAttribute('aria-label','继续动作');
  }
  function takeOver(){hasActed=true;stopAnimation()}
  play.onclick=()=>{
    hasActed=true;
    if(!show){if(stop<0){stop=0;pressed()}demo();return}
    if(!show.paused){pause();return}
    show.paused=false;show.start=performance.now()-show.elapsed;
    play.textContent='暂停';play.setAttribute('aria-label','暂停动作');frame=requestAnimationFrame(animate);
  };
  range.oninput=()=>{takeOver();if(stop<0){stop=0;pressed()}changePosition(gripAt(+range.value))};
  function single(i,deg){
    takeOver();
    const a=rounded(angles);a[i]=deg;
    const most=Math.max(...a);
    stop=presets.findIndex(p=>same(a,p.map(v=>v?most:0)));
    changePosition(a);
  }
  rows.forEach((row,i)=>{
    const el=row.querySelector('input');el.oninput=()=>single(i,+el.value);
  });
  all('[data-stop]').forEach(b=>b.onclick=()=>{
    takeOver();stop=+b.dataset.stop;pressed();
    if(reduce.matches)changePosition(presets[stop]);else start([{end:presets[stop],ms:650}]);
  });
  all('[data-view]').forEach(b=>b.onclick=()=>{hasActed=true;cameraView(b.dataset.view)});
  function adjust(k){
    hasActed=true;
    if(k==='reset'){cameraView(camera.view);return}
    camera.zoom=clamp(camera.zoom*(k==='plus'?1.23:1/1.23),.57,3.7);redraw();
  }
  all('[data-camera]').forEach(b=>b.onclick=()=>adjust(b.dataset.camera));
  find('.live-reset').onclick=()=>{
    takeOver();stop=0;pressed();changePosition([0,0,0]);cameraView('cover');
  };
  const pointers=new Map();
  let drag;
  function pinch(){
    const [a,b]=[...pointers.values()];
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,span:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
  }
  canvas.onpointerdown=e=>{
    if(e.button!==0&&e.button!==2)return;
    e.preventDefault();hasActed=true;canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pointers.size>1){
      if(drag?.finger>=0)single(drag.finger,rounded(angles)[drag.finger]);
      drag={...pinch(),zoom:camera.zoom,pan:camera.pan};return;
    }
    const pan=e.button===2||e.shiftKey;
    const finger=pan?-1:stage.hit(e.clientX,e.clientY);
    if(finger>=0){takeOver();changePosition(rounded(angles))}
    drag={finger,pan,x:e.clientX,y:e.clientY,angle:angles[finger],camera:{...camera}};
    canvas.classList.add('live-dragging');
  };
  canvas.onpointermove=e=>{
    if(!pointers.has(e.pointerId)||!drag)return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pointers.size>1){
      const p=pinch();
      camera.zoom=clamp(drag.zoom*p.span/drag.span,.57,3.7);
      camera.pan=[drag.pan[0]+(p.x-drag.x)/canvas.clientHeight,drag.pan[1]-(p.y-drag.y)/canvas.clientHeight];
    }else{
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y,old=drag.camera;
      if(drag.finger>=0){
        single(drag.finger,clamp(Math.round(drag.angle+dy*180/canvas.clientHeight),0,80));return;
      }
      if(drag.pan)camera.pan=[old.pan[0]+dx/canvas.clientHeight,old.pan[1]-dy/canvas.clientHeight];
      else{
        camera.yaw=old.yaw-dx*4.3/canvas.clientWidth;
        camera.pitch=clamp(old.pitch+dy*3.6/canvas.clientHeight,-1.54,1.54);
      }
    }
    redraw();
  };
  function end(e){
    if(!pointers.delete(e.pointerId))return;
    if(drag?.finger>=0)single(drag.finger,rounded(angles)[drag.finger]);
    drag=null;canvas.classList.remove('live-dragging');
  }
  canvas.oncontextmenu=e=>e.preventDefault();
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=end;
  canvas.onkeydown=e=>{
    if(e.key==='Home')adjust('reset');
    else if(e.key==='+'||e.key==='=')adjust('plus');
    else if(e.key==='-')adjust('minus');
    else if(e.key==='ArrowLeft'||e.key==='ArrowRight')camera.yaw+=e.key==='ArrowLeft'?.16:-.16;
    else if(e.key==='ArrowUp'||e.key==='ArrowDown')camera.pitch=clamp(camera.pitch+(e.key==='ArrowUp'?.16:-.16),-1.54,1.54);
    else if(e.key===' ')play.click();
    else return;
    e.preventDefault();hasActed=true;redraw();
  };
  canvas.addEventListener('wheel',e=>{
    if(document.activeElement!==canvas||e.ctrlKey||e.metaKey)return;
    e.preventDefault();camera.zoom=clamp(camera.zoom*Math.exp(-.0016*e.deltaY),.57,3.7);redraw();
  },{passive:false});
  function fallback(){
    stopAnimation();ready=false;box.remove();host.removeAttribute('data-up');
    if(readout)readout.hidden=true;
  }
  canvas.addEventListener('webglcontextlost',fallback);
  host.prepend(box);host.dataset.up='true';
  if(readout)readout.hidden=false;
  try{
    stopAnimation();place();update();render();
    if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL initialization failed');
  }catch(err){fallback();throw err}
  new ResizeObserver(redraw).observe(canvas);
  const observer=new IntersectionObserver(entries=>{
    visible=entries[0].intersectionRatio>=.2;
    if(!visible&&show&&!show.paused)pause();
    if(visible&&!hasActed&&!reduce.matches){
      hasActed=true;
      changePosition([0,0,0]);
      start([{end:[0,0,0],ms:420},{end:[0,40,40],ms:950},{end:[0,80,80],ms:940}]);
    }
  },{threshold:.2});
  observer.observe(canvas);
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&show&&!show.paused)pause()});
}

const host=document.querySelector('[data-hand]');
if(host)load(host).catch(e=>console.warn('义手模型暂时无法载入，保留静态视图。',e.message));
