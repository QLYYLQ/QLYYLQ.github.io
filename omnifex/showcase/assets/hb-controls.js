const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

export function buildPanel(mini,astra=false){
  const div=document.createElement('div');
  div.className='live-hand'+(mini?' live-compact':'');
  const viewNames=astra?{cover:'拆背盖',full:'整手',inside:'看传动',gears:'看齿轮',slot:'看长槽'}:{cover:'拆背盖',full:'整手',inside:'看传动',drive:'看杠杆',side:'侧面'};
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
  if(astra){
    div.classList.add('astra-panel');
    div.querySelector('.live-pin').remove();
    div.querySelector('.live-mark').textContent='GPT-6.3 Astra';
    div.querySelector('canvas').setAttribute('aria-label','Astra 义手。拖背景或按方向键旋转。上下拖动手指，观察三指一起弯曲。');
  }
  return div;
}

// Keep fine pointer positions without losing 10-degree keyboard steps.
export function bindRange(el,set,settle){
  el.step='0.01';
  el.oninput=()=>set(+el.value);
  el.onchange=()=>settle(+el.value);
  el.onkeydown=e=>{
    const delta={ArrowLeft:-10,ArrowRight:10,ArrowUp:10,ArrowDown:-10}[e.key];
    if(delta){e.preventDefault();set(clamp(Math.round(+el.value/10)*10+delta,0,80))}
  };
}

// Blend adjacent 1° samples only. The original quaternions share a hemisphere.
export function between(a,b,f){
  if(!f)return a;
  const q=a.map((v,i)=>v+f*(b[i]-v));
  const k=Math.hypot(q[0],q[1],q[2],q[3]);
  for(let i=0;i<4;i++)q[i]/=k;
  return q;
}

export function orbit({canvas,stage,view,adjust,redraw,play,interact,begin,angle,single,release}){
  const pointers=new Map();
  let drag;
  function pinch(){
    const [a,b]=[...pointers.values()];
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,span:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
  }
  canvas.onpointerdown=e=>{
    const camera=view();
    if(e.button!==0&&e.button!==2)return;
    e.preventDefault();interact();canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pointers.size>1){
      if(drag?.finger>=0)release(drag.finger);
      drag={...pinch(),zoom:camera.zoom,pan:camera.pan};return;
    }
    const pan=e.button===2||e.shiftKey;
    const finger=pan?-1:stage.hit(e.clientX,e.clientY);
    if(finger>=0)begin(finger);
    drag={finger,pan,x:e.clientX,y:e.clientY,angle:angle(finger),camera:{...camera}};
    canvas.classList.add('live-dragging');
  };
  canvas.onpointermove=e=>{
    const camera=view();
    if(!pointers.has(e.pointerId)||!drag)return;
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pointers.size>1){
      const p=pinch();
      camera.zoom=clamp(drag.zoom*p.span/drag.span,.57,3.7);
      camera.pan=[drag.pan[0]+(p.x-drag.x)/canvas.clientHeight,drag.pan[1]-(p.y-drag.y)/canvas.clientHeight];
    }else{
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y,old=drag.camera;
      if(drag.finger>=0){
        single(drag.finger,clamp(drag.angle+dy*180/canvas.clientHeight,0,80));return;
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
    if(drag?.finger>=0)release(drag.finger);
    drag=null;canvas.classList.remove('live-dragging');
  }
  canvas.oncontextmenu=e=>e.preventDefault();
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=end;
  canvas.onkeydown=e=>{
    const camera=view();
    if(e.key==='Home')adjust('reset');
    else if(e.key==='+'||e.key==='=')adjust('plus');
    else if(e.key==='-')adjust('minus');
    else if(e.key==='ArrowLeft'||e.key==='ArrowRight')camera.yaw+=e.key==='ArrowLeft'?.16:-.16;
    else if(e.key==='ArrowUp'||e.key==='ArrowDown')camera.pitch=clamp(camera.pitch+(e.key==='ArrowUp'?.16:-.16),-1.54,1.54);
    else if(e.key===' ')play.click();
    else return;
    e.preventDefault();interact();redraw();
  };
  canvas.addEventListener('wheel',e=>{
    const camera=view();
    if(document.activeElement!==canvas||e.ctrlKey||e.metaKey)return;
    e.preventDefault();camera.zoom=clamp(camera.zoom*Math.exp(-.0016*e.deltaY),.57,3.7);redraw();
  },{passive:false});
}
