// The same two articulated assemblies used in the full HACKberry case.
import {orbit,bindRange} from './hb-controls.js';
import {renderer} from './hb-scene.js?v=2';
import {mechanism} from './hb-live.js?v=paired';
import {paths} from './hb-cords.js';
import {astraPose,cameraFor} from './hb-astra-live.js?paired';

async function read(url) {
  const response = await fetch('assets/'+url);
  if (!response.ok) throw Error(url);
  return url.endsWith('.json') ? response.json() : response.arrayBuffer();
}
export async function pair(panel) {
  const canvases = [...panel.querySelectorAll('canvas')];
  const contexts = canvases.map(c=>c.getContext('webgl2',{alpha:false,antialias:false,depth:false}));
  if (!contexts.every(Boolean)) return;
  const [o,a,om,am,poses]=await Promise.all([
    read('hb-live-poses.json'),read('hb-astra-live.json'),
    read('img/cases/hb-live.glb'),read('img/cases/hb-astra-live.glb'),read('hand-poses-check.json')
  ]);
  const op=renderer(canvases[0],contexts[0],om,t=>paths(o,t));
  const as=renderer(canvases[1],contexts[1],am);
  const solve=mechanism(o);
  const bar=panel.querySelector('.tc-motion'),slider=bar.querySelector('input');
  let frame=0;
  const freshCamera=()=>{
    const inside=panel.dataset.view==='2';
    const camera=cameraFor(inside?'inside':'cover');
    if (inside) camera.origin=[9,-97,0];
    return camera;
  };
  let camera=freshCamera();
  function paint() {
    frame=0;
    if(panel.hidden||bar.hidden)return;
    const amount=slider.valueAsNumber;
    const blocked=panel.dataset.view==='1';
    const angles=[blocked?0:amount,amount,amount];
    const pose=astraPose(a,amount,blocked?1:0);
    const view=panel.dataset.view==='2'?'inside':'cover';
    if(view==='inside')camera.scale=canvases[0].clientWidth<300?89:77;
    op.draw(angles,solve.transforms(angles),{...camera,view:view==='inside'?'drive':view,filter:undefined});
    as.draw(angles,pose.transforms,camera);
    const text=panel.querySelectorAll('.tc-readout');
    const sample=angles.map(n=>40*Math.round(n/40));
    ['opus','astra'].forEach((tag,i)=>{
      const ratio=poses[tag][sample.join()];
      text[i].textContent=sample.join('° / ')+'° · 力矩比 '+ratio.toFixed(2)+' 倍'+
        (ratio>1.30?' · 超过上限':' · 达标');
    });
    bar.querySelector('output').value=Math.round(amount)+'°';
  }
  function schedule() {if(!frame)frame=requestAnimationFrame(paint)}
  function move(amount){slider.value=amount;schedule()}
  bindRange(slider,move,move);
  const tabs=panel.querySelectorAll('.tc-views button');
  tabs[1].addEventListener('click',()=>{slider.value=80;schedule()});
  bar.querySelector('button').onclick=()=>{slider.value=40;tabs[0].click();schedule()};
  panel.addEventListener('viewchange',()=>{camera=freshCamera();schedule()});
  const reset=bar.querySelector('button');
  function adjust(action){
    if (action==='reset') camera=freshCamera();
    else camera.zoom=Math.min(3.7,Math.max(.57,camera.zoom*(action==='plus'?1.2:1/1.2)));
    schedule();
  }
  canvases.forEach((canvas,i)=>{
    canvas.tabIndex=0;
    canvas.setAttribute('aria-label',(i?'Astra':'Opus')+' 交卷。上下拖彩色手指试握，拖背景或用方向键转动两只手。');
    orbit({canvas,stage:i?as:op,view:()=>camera,adjust,redraw:schedule,play:reset,
      interact:()=>{},begin:()=>{},angle:()=>slider.valueAsNumber,
      single:(finger,angle)=>move(angle),release:()=>{}});
  });
  const observer=new ResizeObserver(schedule);
  const fallback=()=>{
    observer.disconnect();
    bar.hidden=true;
    panel.classList.remove('tc-live');
    panel.querySelector('.tc-views').hidden=true;
    for(const c of canvases){
      c.hidden=true;
      c.parentNode.querySelector('img').hidden=false;
    }
  };
  for(const c of canvases){
    c.addEventListener('webglcontextlost',fallback);
    c.hidden=false;observer.observe(c);
  }
  bar.hidden=false;
  panel.classList.add('tc-live');
  panel.querySelector('.tc-views').hidden=false;
  try{paint()}catch(e){fallback()}
}
