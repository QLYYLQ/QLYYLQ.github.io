/* The only model is the single unlit, indexed primitive produced by hb_stress.py.
   Keep the annotated plate available without JS, WebGL or a network request. */
(() => {
  "use strict";
  const group = document.getElementById("stress-switch");
  const viewer = document.getElementById("stress-3d");
  const plate = document.getElementById("stress-plate");
  const canvas = document.getElementById("stress-canvas");
  const presets = {
    whole: { target:[19.6,-100.5,1.8], yaw:Math.atan2(.68,.88), pitch:.35, height:21 },
    hole: { target:[23.35,-100.5,3.5], yaw:Math.atan2(.36,1), pitch:.14, height:3.85 }
  };
  function start(bytes) {
    const gl = canvas.getContext("webgl", { antialias:true, alpha:false });
    if (!gl) return;
    const header = new DataView(bytes);
    const length = header.getUint32(12,true);
    const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,length)));
    const mesh = doc.meshes[0].primitives[0];
    const program = gl.createProgram();
    function shader(type,src) {
      const s = gl.createShader(type);
      gl.shaderSource(s,src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
      gl.attachShader(program,s);
    }
    shader(gl.VERTEX_SHADER,`
      attribute vec3 position;
      attribute vec2 field;
      uniform vec3 right, topAxis, eye, target;
      varying vec2 values;
      void main(){
        vec3 q = position - target;
        gl_Position = vec4(dot(q,right),dot(q,topAxis),-dot(q,eye)/32.,1.);
        values = field;
      }`);
    shader(gl.FRAGMENT_SHADER,`
      precision highp float;
      uniform float load;
      varying vec2 values;
      // The same piecewise linear sRGB scale as the two annotated figures.
      vec3 ramp(float p){
        vec3 rgb = vec3(20.,52.,98.);
        rgb = mix(rgb,vec3(23.,95.,159.),clamp(p / 10.,0.,1.));
        rgb = mix(rgb,vec3(20.,157.,172.),clamp((p-10.) / 15.,0.,1.));
        rgb = mix(rgb,vec3(108.,202.,165.),clamp((p-25.) / 15.,0.,1.));
        rgb = mix(rgb,vec3(255.,218.,99.),clamp((p-40.) / 13.7,0.,1.));
        rgb = mix(rgb,vec3(255.,132.,46.),clamp((p-53.7) / 71.3,0.,1.));
        rgb = mix(rgb,vec3(235.,55.,36.),clamp((p-125.) / 139.5,0.,1.));
        return mix(rgb,vec3(178.,10.,55.),clamp((p-264.5) / 162.2,0.,1.));
      }
      void main(){
        vec3 rgb = values.y < .5 ? vec3(154.,164.,169.) : ramp(load * values.x);
        gl_FragColor = vec4(rgb/255.,1.);
      }`);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    function upload(index,attr) {
      const a = doc.accessors[index], view = doc.bufferViews[a.bufferView];
      const target = attr ? gl.ARRAY_BUFFER : gl.ELEMENT_ARRAY_BUFFER;
      const src = new Uint8Array(bytes,28 + length + (view.byteOffset || 0),view.byteLength);
      gl.bindBuffer(target,gl.createBuffer());
      gl.bufferData(target,src,gl.STATIC_DRAW);
      if (attr) {
        const location = gl.getAttribLocation(program,attr);
        gl.enableVertexAttribArray(location);
        gl.vertexAttribPointer(location,a.type === "VEC2" ? 2 : 3,a.componentType,false,0,a.byteOffset || 0);
      }
      return a;
    }
    upload(mesh.attributes.POSITION,"position");
    upload(mesh.attributes._FIELD,"field");
    const faces = upload(mesh.indices);
    const locations = {};
    for (const name of ["right","topAxis","eye","target","load"]) locations[name] = gl.getUniformLocation(program,name);
    gl.clearColor(.973,.969,.949,1);
    gl.enable(gl.DEPTH_TEST);
    const range = document.getElementById("hb-load");
    const readout = document.getElementById("hb-load-output");
    // C9. All contact directions and positions stay fixed in this illustration.
    const proofStress = 264.48152840003524;
    const pinForce = 31.662051670991083;
    let current, yaw, pitch, zoom;
    let drag = null;
    function draw() {
      if (viewer.hidden || !canvas.clientWidth) return;
      const pixelScale = Math.min(2,window.devicePixelRatio || 1);
      const w = Math.round(canvas.clientWidth*pixelScale), h = Math.round(canvas.clientHeight*pixelScale);
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
      }
      const c = Math.cos(yaw), s = Math.sin(yaw), t = Math.sin(pitch), u = Math.cos(pitch);
      const scale = 2 * zoom / presets[current].height;
      const x = scale * h/w;
      gl.viewport(0,0,w,h);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.uniform3f(locations.right,-s*x,c*x,0);
      gl.uniform3f(locations.topAxis,-c*t*scale,-s*t*scale,u*scale);
      gl.uniform3f(locations.eye,c*u,s*u,t);
      gl.uniform3fv(locations.target,presets[current].target);
      gl.uniform1f(locations.load, range.valueAsNumber / 100);
      gl.drawElements(gl.TRIANGLES,faces.count,faces.componentType,0);
    }
    function reset() {
      ({yaw,pitch} = presets[current]);
      zoom = 1;
      draw();
    }
    function camera(key) {
      for (const b of group.querySelectorAll("button")) b.setAttribute("aria-pressed",b.dataset.camera === key);
      plate.hidden = key !== "plate";
      viewer.hidden = !plate.hidden;
      current = key;
      if (plate.hidden) reset();
    }
    function step(action) {
      if (action === "reset") return reset();
      if (action === "in") zoom = Math.min(5,zoom*1.22);
      if (action === "out") zoom = Math.max(.17,zoom/1.22);
      if (action === "left") yaw -= .28;
      if (action === "right") yaw += .28;
      if (action === "up") pitch = Math.min(1.55,pitch+.22);
      if (action === "down") pitch = Math.max(-1.55,pitch-.22);
      draw();
    }
    for (const b of group.querySelectorAll("button")) b.addEventListener("click",() => camera(b.dataset.camera));
    for (const b of viewer.querySelectorAll("button")) b.addEventListener("click",() => step(b.dataset.orbit));
    canvas.addEventListener("keydown",e => {
      const action = {ArrowLeft:"left",ArrowRight:"right",ArrowUp:"up",ArrowDown:"down","+":"in","=":"in","-":"out",Home:"reset"}[e.key];
      if (action) { e.preventDefault(); step(action); }
    });
    canvas.addEventListener("pointerdown",e => {
      if (!e.isPrimary || e.button !== 0) return;
      drag = {x:e.clientX,y:e.clientY,yaw,pitch};
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove",e => {
      if (!drag || !canvas.hasPointerCapture(e.pointerId)) return;
      const speed = 4 / Math.min(canvas.clientWidth,canvas.clientHeight);
      yaw = drag.yaw - (e.clientX-drag.x)*speed;
      pitch = Math.min(1.55,Math.max(-1.55,drag.pitch + (e.clientY-drag.y)*speed));
      draw();
    });
    canvas.addEventListener("lostpointercapture",() => {drag = null;});
    canvas.addEventListener("webglcontextlost",() => {
      camera("plate");
      group.hidden = true;
    });
    function setLoad() {
      const fraction = range.valueAsNumber / 100;
      const score = fraction * proofStress;
      const pct = range.valueAsNumber.toFixed(1).replace(/\.0$/, "");
      const status = score.toFixed(1) === "53.7" ? "接近树脂上限" : score > 53.7 ? "超过树脂上限" : "低于树脂上限";
      readout.textContent = pct + "%　·　销的推力 " + (fraction * pinForce).toFixed(2) + " N";
      document.getElementById("hb-load-stress").textContent = score.toFixed(1) + " MPa";
      const note = document.getElementById("hb-load-status");
      note.textContent = status;
      note.classList.toggle("ok", score.toFixed(1) < 53.7);
      draw();
    }
    range.addEventListener("input",setLoad);
    for (const b of viewer.querySelectorAll("button[data-load]")) b.addEventListener("click",() => {
      range.value = b.dataset.load;
      setLoad();
    });
    setLoad();
    new ResizeObserver(draw).observe(canvas);
    group.hidden = false;
  }
  fetch("assets/img/cases/hb-stress.glb")
    .then(res => {if (!res.ok) throw Error(res.status); return res.arrayBuffer();})
    .then(start).catch(() => {group.hidden = true;});
})();
