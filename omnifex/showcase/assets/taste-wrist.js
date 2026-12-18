// Use the wrist collision check's rigid transforms. The load readings are fixed.
import {renderer} from './hb-scene.js?v=3';

function pose(fe,ru){
  const y=fe*Math.PI/180,x=ru*Math.PI/180;
  const sx=Math.sin(x/2),cx=Math.cos(x/2),sy=Math.sin(y/2),cy=Math.cos(y/2);
  // Qx Qy, translated so the wrist centre (0,0,40) remains fixed.
  return [sx*cy,cx*sy,sx*sy,cx*cy,-40*Math.sin(y),
          40*Math.sin(x)*Math.cos(y),40*(1-Math.cos(x)*Math.cos(y))];
}

export async function wrists(panel){
  const canvases=[...panel.querySelectorAll('canvas')];
  const gl=canvases.map(c=>c.getContext('webgl2',{alpha:false,antialias:false,depth:false}));
  if(!gl.every(Boolean))return;
  const stages=await Promise.all(canvases.map(async(c,i)=>{
    const url=c.parentNode.querySelector('img').src.replace(/\.webp$/,'.glb');
    const response=await fetch(url);
    if(!response.ok)throw Error(url);
    return renderer(c,gl[i],await response.arrayBuffer());
  }));
  const bar=panel.querySelector('.tc-motion');
  const controls=[...bar.querySelectorAll('input')];
  const outputs=bar.querySelectorAll('output');
  const camera={view:'cover',origin:[0,0,34],scale:94,zoom:1,pan:[0,0]};
  let frame=0,live=true;
  function fallback(){
    live=false;
    observer.disconnect();
    bar.hidden=true;
    panel.classList.remove('wrist-live');
    canvases.forEach(c=>c.hidden=true);
  }
  function draw(){
    frame=0;
    if(!live||panel.hidden||panel.dataset.view!=='0')return;
    const rotation=pose(...controls.map(c=>c.valueAsNumber));
    controls.forEach((c,i)=>outputs[i].value=c.value+'°');
    try {
      for(const stage of stages)stage.draw([0,0,0],{
        carpal_tendon_bridge:rotation,ratchet_pawl_arm:rotation
      },camera);
    }catch(e){fallback()}
  }
  function schedule(){if(!frame && live)frame=requestAnimationFrame(draw)}
  function reset(){
    camera.yaw=-.7;camera.pitch=.43;
    controls.forEach(c=>c.value=0);schedule();
  }
  const observer=new ResizeObserver(schedule);
  for(const canvas of canvases){
    let drag;
    canvas.addEventListener('pointerdown',e=>{
      canvas.setPointerCapture(e.pointerId);
      drag=[e.clientX,e.clientY,camera.yaw,camera.pitch];
    });
    canvas.addEventListener('pointermove',e=>{
      if(!drag||!canvas.hasPointerCapture(e.pointerId))return;
      camera.yaw=drag[2]-(e.clientX-drag[0])*.013;
      camera.pitch=Math.max(-1.48,Math.min(1.48,drag[3]+(e.clientY-drag[1])*.013));
      schedule();
    });
    canvas.addEventListener('lostpointercapture',()=>drag=null);
    canvas.addEventListener('webglcontextlost',fallback);
    canvas.hidden=false;
    observer.observe(canvas);
  }
  controls.forEach(c=>c.oninput=schedule);
  bar.querySelector('button').onclick=reset;
  panel.addEventListener('viewchange',schedule);
  bar.hidden=false;
  panel.classList.add('wrist-live');
  reset();
}
