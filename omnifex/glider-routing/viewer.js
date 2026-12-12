'use strict';
const get = id => document.getElementById(id);
const models=['astra','opus'];
const lanes='R7 R6 R5 R4 R3 R2 PCLK G7 G6 G5 G4 G3 G2 B7 B6 B5 B4 B3 B2 DE HS VS'.split(' ');
const pairs=['D2','D1','D0','CK'];
const modes={
  bus:{frame:[112.4,80.6,60,41],counts:['22 / 22 路接通','7 / 22 路接通'],notes:['21 条新主干，分为 9 路和 12 路','15 路像素信号仍未连接'],hint:'点选 B6 查看双路径，或点 R7 看缺失的连接。两块板上的浅黄色线是原有 G5 所在的网络。'},
  fpga:{frame:[94,69,22.2,14],counts:['22 / 22 路接通','7 / 22 路接通'],notes:['先排好主干，再逐根接到 FPGA','背面已布线的信号限制了后续路径'],hint:'圆形阵列是 U1 的焊球。放大查看信号如何从焊球引到过孔，再切换至背面走线。'},
  hdmi:{frame:[143.2,96.85,16.5,11.8],counts:['4 / 4 对接通','3 / 4 对接通'],notes:['4 对差分线均在正面，对内等长','D2 负线从 D9 到接口一段未接通'],hint:'选择一对查看正负两根走线的铜长。Opus 的 D2 负线缺了一段，虚线指示断点。'},
  all:{frame:[113.8,82.9,76,52],counts:['0 个未连项','17 个未连项'],notes:['34 个器件回到板内，新增 92 个过孔','34 个器件回到板内，新增 81 个过孔'],hint:'高亮像素总线与 HDMI 差分线。打开「未连线」可以查看全部 17 处断点。'}
};
let mode='bus',net='',layer=-1,gaps=false,zoom=1,dx=0,dy=0;
const view=models.map(id=>{
  const box=get(id), c=box.querySelector('canvas');
  return {id,box,c,ctx:c.getContext('2d'),b:boards[id],tone:id==='astra'?'#58f5cd':'#ffad5b'};
});
const isPair=n=>pairs.includes(n.slice(0,-1));
const visible=n=>n&&(mode==='all'||(mode==='hdmi'?isPair(n):!isPair(n)));
const selected=n=>!!n&&(n===net||(mode==='hdmi'&&n.slice(0,-1)===net));
// Isolate the two continuous B.Cu chains by exact shared endpoints, starting at a via centre.
const twins={B6:['40.50','44.39'],B7:['40.18','40.08'],DE:['39.46','39.38']};
const firstBranch=new Set();
for(const name of Object.keys(twins)){
  const via=boards.opus.via.find(v=>v[4]===name);
  const paths=boards.opus.tr.filter(r=>r[5]===1&&r[6]===name);
  const seen=new Set([via[0]+','+via[1]]);
  let changed=true;
  while(changed){
    changed=false;
    for(const row of paths){
      if(firstBranch.has(row))continue;
      const [x,y,u,v]=row, a=x+','+y,b=u+','+v;
      if(seen.has(a)||seen.has(b)){seen.add(a);seen.add(b);firstBranch.add(row);changed=true;}
    }
  }
}
function plot(){
  const joint=lanes.filter(n=>boards.opus.stats[n]).sort((a,b)=>boards.opus.stats[b][0]-boards.astra.stats[b][0]-(boards.opus.stats[a][0]-boards.astra.stats[a][0]));
  const bars=(a,o,s=1)=>'<span><i style="width:'+a*s+'%"></i><i style="width:'+o*s+'%"></i></span><b>'+a.toFixed(2)+'</b><b>'+o.toFixed(2)+'</b>';
  get('lengthPlot').innerHTML=joint.map(n=>'<button class="row" data-jump="bus:'+n+'"><span>'+n+' ↗</span>'+bars(boards.astra.stats[n][0],boards.opus.stats[n][0],100/90)+'</button>').join('');
  const scores=[
    ['01','走线直接性',.997731,.968475],['02','过孔用量',1,1],['03','角度与短线',.906977,.596154],
    ['09','锐角控制',.984032,.976994],['14','电源线宽',.932631,.487997],
    ['23','多余折角',.72,.10484],['24','成束走线',.729338,.283816]
  ];
  get('routePlot').innerHTML=scores.map(([id,title,a,o])=>'<div class="row"><span><em>PB'+id+'</em>'+title+'</span>'+bars(a*100,o*100)+'</div>').join('');
}
function render(v){
  const {c,ctx:t,b,tone}=v;
  const w=c.clientWidth,h=c.clientHeight,d=Math.min(3,Math.max(1.6,window.devicePixelRatio||1));
  if(!w||!h)return;
  const W=Math.round(w*d),H=Math.round(h*d);
  if(c.width!==W||c.height!==H){c.width=W;c.height=H;}
  const [X,Y,bw,bh]=modes[mode].frame;
  const z=Math.min(w/bw,h/bh)*zoom;v.z=z;
  const x0=w/2-(X+dx)*z,y0=h/2-(Y+dy)*z;
  t.setTransform(d,0,0,d,0,0);t.fillStyle='#09171f';t.fillRect(0,0,w,h);
  t.save();t.translate(x0,y0);t.scale(z,z);
  t.lineJoin='round';t.lineCap='round';t.lineWidth=.65/z;t.strokeStyle='#172831';
  const step=z<21?5:z<50?2:1;
  t.beginPath();
  for(let x=70;x<157;x+=step){t.moveTo(x,45);t.lineTo(x,117);}
  for(let y=45;y<117;y+=step){t.moveTo(70,y);t.lineTo(157,y);}
  t.stroke();
  const visibleLayer=l=>layer===-1||layer===l;
  const detail=net!=='';const wires=new Map(), bright=[];
  for(const row of b.tr){
    const [x,y,u,r,a,l,n]=row;
    if(!visibleLayer(l))continue;
    if(visible(n)&&(!detail||selected(n))){bright.push(row);continue;}
    const key=a+'|'+(visible(n)?4:l);
    if(!wires.has(key))wires.set(key,new Path2D());
    const p=wires.get(key);p.moveTo(x,y);p.lineTo(u,r);
  }
  for(const [key,p] of wires){
    const [a,l]=key.split('|').map(Number);
    t.strokeStyle=['#20333d','#243e49','#1d303d','#182b33',v.id==='astra'?'#276557':'#815138'][l];
    t.lineWidth=Math.max(a,.50/z);t.stroke(p);
  }
  function pad(row,color){
    let [x,y,a,r,l,round,n]=row;
    t.beginPath();
    if(round)t.ellipse(x,y,a/2,r/2,0,0,Math.PI*2);
    else t.roundRect(x-a/2,y-r/2,a,r,Math.min(.055,a/5,r/5));
    t.fillStyle=color;t.fill();
  }
  function hole(row,color){
    const [x,y,a,r]=row;
    t.beginPath();t.arc(x,y,Math.max(a/2,.95/z),0,Math.PI*2);t.fillStyle=color;t.fill();
    t.beginPath();t.arc(x,y,Math.max(r/2,.45/z),0,Math.PI*2);t.fillStyle='#061219';t.fill();
  }
  for(const p of b.pads)if(visibleLayer(p[4]))pad(p,p[4]===0?'#40515a':'#334a55');
  for(const p of b.via)hole(p,'#435b66');
  const color=n=>detail?((mode==='hdmi'&&n.endsWith('N'))?'#fff3c7':tone):n==='G5'?'#ffe577':tone;
  bright.sort((a,b)=>Number(a[6]==='G5')-Number(b[6]==='G5'));
  for(const row of bright){
    const [x,y,u,r,a,l,n]=row;
    t.beginPath();t.moveTo(x,y);t.lineTo(u,r);t.lineWidth=Math.max(a,(detail?2.25:.95)/z);
    t.strokeStyle=v.id==='opus'&&twins[net]&&firstBranch.has(row)?'#9fbeff':color(n);t.stroke();
  }
  for(const p of b.pads)if(visibleLayer(p[4])&&visible(p[6])&&(!detail||selected(p[6])))pad(p,color(p[6]));
  for(const p of b.via)if(visible(p[4])&&(!detail||selected(p[4])))hole(p,color(p[4]));
  if(gaps)for(const [n,[x,y,u,r]] of Object.entries(b.gaps)){
    if(detail?!selected(n):!visible(n)||n==='GND'&&mode!=='all')continue;
    t.save();t.strokeStyle='#ff777a';t.lineWidth=(detail?1.8:1.1)/z;
    t.setLineDash([4/z,4/z]);t.beginPath();t.moveTo(x,y);t.lineTo(u,r);t.stroke();t.setLineDash([]);
    for(const [a,b] of [[x,y],[u,r]]){
      t.beginPath();t.arc(a,b,(detail?5:2.8)/z,0,Math.PI*2);t.stroke();
    }t.restore();
  }
  t.restore();
  // Overlays stay readable when zoom changes.
  function label(txt,x,y){
    const u=x0+x*z,r=y0+y*z;
    const size=w<405?10:11;
    t.font='600 '+size+'px Menlo, monospace';const ww=t.measureText(txt).width+12;
    if(u<ww/2+3||u>w-ww/2-3||r<14||r>h-14)return;
    t.beginPath();t.roundRect(u-ww/2,r-10,ww,20,4);t.fillStyle='#0c1a23ef';t.fill();
    t.lineWidth=.85;t.strokeStyle='#58737f';t.stroke();t.textAlign='center';t.textBaseline='middle';t.fillStyle='#eff8fa';t.fillText(txt,u,r+.6);
  }
  if(!detail&&zoom<2.2){
    if(mode==='bus'||mode==='all'){
      label('U1 · FPGA',90.5,78.7);label('U15',...b.refs.U15);
      if(mode==='all')label('HDMI',146,105);
    }else if(mode==='fpga'){label('U1 · BGA',89,74.1);}
    else {label('D9',b.refs.D9[0],b.refs.D9[1]-1.8);label('D10',b.refs.D10[0],b.refs.D10[1]+1.89);}
  }
  const mm=[10,5,2,1,.5,.2,.1].find(n=>n*z<=w*.135)||.1;
  t.fillStyle='#0b1923ec';t.fillRect(9,h-30,mm*z+59,22);
  t.strokeStyle='#a7bdc8';t.lineWidth=1.35;t.beginPath();t.moveTo(16,h-22);t.lineTo(16,h-17);t.lineTo(16+mm*z,h-17);t.lineTo(16+mm*z,h-22);t.stroke();
  t.textAlign='left';t.textBaseline='middle';t.fillStyle='#c2d6dc';t.font='10px Menlo, monospace';t.fillText(mm+' mm',22+mm*z,h-18);
}
let pending=false;
function redraw(){
  if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;view.forEach(render);});
}
function status(){
  const hd=mode==='hdmi', m=modes[mode];
  document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
  document.querySelectorAll('[data-net]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.net===net));
  get('gaps').setAttribute('aria-pressed',gaps);get('layer').value=String(layer);
  get('hint').textContent=net?(hd?'显示 P / N 两根线的现有铜长。断开的线路无法据此比较对内等长。':'显示整条网络的铜长，不计过孔垂直长度。点「全部」恢复线束。'):m.hint;
  if(net==='G5')get('hint').textContent='G5 背面主干是起点已有的走线。两份交卷都保留了它，并补齐了电阻端的连接。';
  if(twins[net])get('hint').textContent='Opus 的 '+net+' 在同一对过孔间有两条背面路径。蓝色 '+twins[net][0]+' mm，橙色 '+twins[net][1]+' mm。两条均计入铜长。';
  if(layer!==-1&&!(layer===1&&twins[net]))get('hint').textContent='已筛选可见铜层。过孔始终显示，长度和连通状态按完整板图计算。';
  for(const [i,v] of view.entries()){
    const a=v.b.stats;
    v.box.querySelector('.count').textContent=m.counts[i];
    let note=m.notes[i];
    if(net){
      if(hd)note='<strong>'+net+'</strong>　P '+a[net+'P'][0].toFixed(3)+' / N '+a[net+'N'][0].toFixed(3)+' mm　'+(v.b.gaps[net+'N']?'N 线未通':'已接通');
      else note='<strong>DPI_'+net+'</strong>　'+(!a[net]?'未接通 · 无该网铜线':a[net][0].toFixed(3)+' mm　'+a[net][2]+' 段　'+a[net][1]+' 个过孔');
    }
    v.box.querySelector('.readout').innerHTML=note;
  }
  redraw();
}
function pick(which,n=''){
  mode=which;net=n;
  gaps=mode==='hdmi'||!!(n&&boards.opus.gaps[n]);
  layer=-1;dx=0;dy=0;scale(1);
  const hd=mode==='hdmi';
  get('legend').textContent=hd?'粉点标记 Opus 未接通的差分对':'粉点标记 Opus 未接通的信号';
  get('nets').replaceChildren();
  for(const signal of ['',...(hd?pairs:lanes)]){
    const btn=document.createElement('button');btn.dataset.net=signal;btn.textContent=signal||'全部';
    if(signal.length>=4||!signal)btn.classList.add('long');
    if(boards.opus.gaps[hd?signal+'N':signal])btn.classList.add('miss');
    btn.setAttribute('aria-label',signal?signal+(btn.classList.contains('miss')?'，Opus 未接通':'，双方均接通'):'显示全部');
    btn.onclick=()=>{net=signal===net?'':signal;gaps=hd||!!(net&&boards.opus.gaps[net]);status();};
    get('nets').append(btn);
  }status();
}
function scale(value){
  zoom=Math.max(1,Math.min(8,value));if(zoom===1)dx=dy=0;
  get('reset').textContent=zoom.toFixed(1)+'×';get('out').disabled=zoom<=1;get('in').disabled=zoom>=8;redraw();
}
get('layer').onchange=e=>{layer=Number(e.target.value);status();};
get('gaps').onclick=()=>{gaps=!gaps;status();};
get('in').onclick=()=>scale(zoom*1.5);get('out').onclick=()=>scale(zoom/1.5);get('reset').onclick=()=>scale(1);
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>pick(b.dataset.mode));
for(const v of view){
  const c=v.c;let drag=null;
  function pan(x,y){
    const [x0,y0,bw,bh]=modes[mode].frame;
    dx=Math.min(bw/2,Math.max(-bw/2,dx+x/v.z));dy=Math.min(bh/2,Math.max(-bh/2,dy+y/v.z));redraw();
  }
  c.onpointerdown=e=>{drag=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId);};
  c.onpointermove=e=>{
    if(!drag)return;
    pan(drag[0]-e.clientX,drag[1]-e.clientY);drag=[e.clientX,e.clientY];
  };
  c.onlostpointercapture=()=>drag=null;
  c.onkeydown=e=>{
    const p={ArrowLeft:[-36,0],ArrowRight:[36,0],ArrowUp:[0,-36],ArrowDown:[0,36]};
    if(p[e.key])pan(...p[e.key]);else if(e.key==='+')scale(zoom*1.5);else if(e.key==='-')scale(zoom/1.5);else if(e.key==='0')scale(1);else return;
    e.preventDefault();
  };
  new ResizeObserver(redraw).observe(c);
}
plot();
document.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>{
  pick(...b.dataset.jump.split(':'));get('compare').scrollIntoView({block:'start'});
});
const startNet=new URLSearchParams(location.search).get('net');
pick(pairs.includes(startNet)?'hdmi':'bus',pairs.concat(lanes).includes(startNet)?startNet:'');
