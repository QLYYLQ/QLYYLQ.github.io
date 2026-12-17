import {buildPanel,bindRange,orbit,between} from './hb-controls.js';
import {renderer,point} from './hb-scene.js?v=2';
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
export function mechanism(data){
  const lookup=new Map([...data.poses,...data.extra].map(row=>[row.deg.join(),row]));

  const phalanges=Object.keys(data.motion).map(k=>[k,data.fingers.indexOf(k.split('_')[0])]);
  if(lookup.size!==729||phalanges.length!==15)throw Error('missing motion frames');
  function transforms(angles){
    const result={...data.fixed};
    for(const [part,i] of phalanges){
      const f=angles[i],j=Math.floor(f),seq=data.motion[part];
      result[part]=between(seq[j],seq[j+1],f-j);
    }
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
  return {transforms,lookup};
}

function controls(){
  return `<div class="live-heading"><span>指根转角</span><span>净力矩 · N·mm</span></div>
    ${labels.map((name,i)=>`<label style="--digit:${colors[i]}"><span>${name}</span>
        <input type="range" aria-label="${name}指根转角" min="0" max="80" step="10">
        <span class="live-deg"></span><b></b></label>`).join('')}
    <div class="live-result"><span>最大与最小力矩之比</span><b></b></div>
    <p class="live-detail">读数取最近的 10° 刻度，上限是 1.30 倍。小指停在 0°、另两指弯到 80° 时，后两指各分到小指约三成的力矩。</p>`;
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
  const {transforms,lookup}=mechanism(data);
  const stage=renderer(canvas,gl,bytes,t=>paths(data,t));
  let angles=reduce.matches?[0,80,80]:[0,0,0],camera=atHome(),stop=1;
  let show=null,frame=0,visible=false,hasActed=false,ready=true,resetFrame=0;
  const readout=document.getElementById('live-force');
  if(readout)readout.innerHTML=controls();
  const rows=readout?[...readout.querySelectorAll('label')]:[];
  const play=find('.live-play'),range=find('.live-range'),pin=find('.live-pin');
  const gripAt=value=>labels.map((_,i)=>i===stop-1?0:value);
  const place=()=>all('[data-view]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.view===camera.view));
  let shownStop;
  function pressed(){
    if(shownStop===stop)return;
    shownStop=stop;
    all('[data-stop]').forEach(el=>el.setAttribute('aria-pressed',+el.dataset.stop===stop));
  }
  const score=readout?.querySelector('.live-result b');
  const summary=find('.live-foot span'),degree=find('.live-angle');
  const digits=rows.map(row=>[row.querySelector('input'),row.querySelector('.live-deg'),row.querySelector('b')]);
  let sampled='',prevMax='',prevPose='';
  function update(){
    // Keep measurements on the nearest solved grid point. The model turns
    // between samples, while both readout columns stay in the same units.
    const max=Math.max(...angles),key=rounded(angles).join(),angleKey=angles.join();
    const custom=stop<0;
    if(prevMax!==max+':'+custom){
      range.value=max;
      range.setAttribute('aria-valuetext',custom?'手指角度不同':Math.round(max)+' 度');
      const shown=custom?'分指':Math.round(max)+'°';
      if(degree.textContent!==shown)degree.textContent=shown;
      prevMax=max+':'+custom;
    }
    if(angleKey!==prevPose){
      digits.forEach(([el,label],i)=>{
        const value=Math.round(angles[i])+'°';
        el.value=angles[i];
        if(label.textContent===value)return;
        el.setAttribute('aria-valuetext',Math.round(angles[i])+' 度');
        label.textContent=value;
      });
      prevPose=angleKey;
    }
    if(sampled!==key){
      sampled=key;
      const {ratio,net}=lookup.get(key);
      digits.forEach(([, ,cell],i)=>{cell.textContent=net[i].toFixed(2)});
      const value=ratio.toFixed(Math.abs(ratio-1.3)<.005?3:2)+' 倍';
      if(score){
        score.textContent=value;
        score.className=ratio>1.3?'live-bad':'live-good';
      }else{
        summary.textContent='力矩比 '+value+' / 上限 1.30';
        summary.title='取最近的 10° 刻度，补算姿势不计分';
      }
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
  function changePosition(deg,immediate=false){
    angles=deg.map(x=>clamp(x,0,80));
    update();
    if(angles.join()!==lastKey){
      if(immediate){cancelAnimationFrame(resetFrame);resetFrame=0;render()}else redraw();
    }
  }
  function animate(now){
    if(!show||show.paused||!ready)return;
    const seg=show.segments[0],t=clamp((now-show.start)/seg.ms,0,1);
    changePosition(seg.end.map((v,i)=>show.from[i]+(v-show.from[i])*ease(t)),true);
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
    segments.push({end:gripAt(80),ms:1950});
    start(segments);
  }
  function pause(){
    if(!show)return;
    show.paused=true;show.elapsed=performance.now()-show.start;cancelAnimationFrame(frame);frame=0;
    play.textContent='继续';play.setAttribute('aria-label','继续动作');
  }
  function takeOver(){hasActed=true;if(show)stopAnimation()}
  play.onclick=()=>{
    hasActed=true;
    if(!show){if(stop<0){stop=0;pressed()}demo();return}
    if(!show.paused){pause();return}
    show.paused=false;show.start=performance.now()-show.elapsed;
    play.textContent='暂停';play.setAttribute('aria-label','暂停动作');frame=requestAnimationFrame(animate);
  };
  function settle(to){
    if(stop<0){
      const most=Math.max(...to);
      stop=presets.findIndex(p=>same(to,p.map(v=>v?most:0)));
    }
    if(same(angles,to))return;
    if(reduce.matches)changePosition(to);
    else start([{end:to,ms:105}]);
  }
  bindRange(range,v=>{takeOver();if(stop<0)stop=0;changePosition(gripAt(v))},()=>settle(rounded(angles)));
  function single(i,deg){
    takeOver();
    const a=rounded(angles);a[i]=deg;
    const most=Math.max(...a);
    stop=presets.findIndex(p=>same(a,p.map(v=>v?most:0)));
    changePosition(a);
  }
  rows.forEach((row,i)=>{
    bindRange(row.querySelector('input'),v=>single(i,v),()=>settle(rounded(angles)));
  });
  all('[data-stop]').forEach(b=>b.onclick=()=>{
    takeOver();stop=+b.dataset.stop;pressed();
    if(reduce.matches||same(angles,presets[stop]))changePosition(presets[stop]);else start([{end:presets[stop],ms:650}]);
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
  orbit({canvas,stage,view:()=>camera,adjust,redraw,play,
    interact:()=>{hasActed=true},begin:()=>{takeOver();changePosition(rounded(angles))},
    angle:i=>angles[i],single,release:i=>settle(rounded(angles))});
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
      start([{end:[0,0,0],ms:320},{end:[0,80,80],ms:2040}]);
    }
  },{threshold:.2});
  observer.observe(canvas);
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&show&&!show.paused)pause()});
}

const host=document.querySelector('[data-hand]');
if(host){
  const boot=()=>load(host).catch(e=>console.warn('义手模型暂时无法载入，保留静态视图。',e.message));
  if(location.hash==='#trial'){
    const lazy=new IntersectionObserver(([entry])=>{
      if(entry.isIntersecting){lazy.disconnect();boot()}
    },{rootMargin:'480px'});
    lazy.observe(host);
  }else boot();
}
