/* SSG-48. Positions in mm, angles in radians. All transforms act on the
   canonical STEP meshes in the same XY plane used by C2 and C3. */
(() => {
  'use strict';
  const {cos, sin, atan2, hypot, sqrt} = Math;
  const heading = (a, b) => atan2(b[1] - a[1], b[0] - a[0]);
  const identity = [1, 0, 0, 0];

  // Rotate around the original pin, then move it to the new pin location.
  function rigid(angle, pin, target = pin) {
    const c = cos(angle), s = sin(angle);
    return [c, s, target[0] - c*pin[0] + s*pin[1], target[1] - s*pin[0] - c*pin[1]];
  }

  function solve(model, position) {
    const {pivot, hinge, B, C, a, b, c, tip, theta, branch} = model;
    const i = Math.min(9, Math.floor(position));
    const angle = theta[i] + (position - i) * (theta[i+1] - theta[i]);
    const crank = [pivot[0] + a*cos(angle), pivot[1] + a*sin(angle)];
    // Same circle intersection as check._solve_fourbar. Only crank angle is
    // interpolated. Every link retains its length at every intermediate pose.
    const dx = crank[0] - hinge[0], dy = crank[1] - hinge[1];
    const d = hypot(dx, dy), x = (d*d + c*c - b*b)/(2*d);
    const h = branch * sqrt(c*c - x*x);
    const joint = [hinge[0] + (dx*x - dy*h)/d, hinge[1] + (dy*x + dx*h)/d];
    const finger = rigid(heading(hinge, joint) - heading(hinge, C), hinge);
    return {
      gap: 2 * (finger[0]*tip[0] - finger[1]*tip[1] + finger[2]),
      parts: [identity, rigid(angle - theta[0], pivot),
              rigid(heading(crank, joint) - heading(B, C), B, crank), finger]
    };
  }

  const vertex = `#version 300 es
    layout(location=0) in vec3 position;
    layout(location=1) in vec3 normal;
    uniform vec4 part, view;
    uniform float side;
    out vec3 N;
    vec3 rotatePart(vec3 p) {
      return vec3(part.x*p.x-part.y*p.y, part.y*p.x+part.x*p.y, p.z);
    }
    vec3 project(vec3 point) {
      vec3 p = vec3(side*point.x, -point.z, point.y);
      vec3 front = normalize(vec3(.26, -.99, .25));
      vec3 right = normalize(vec3(.99, .26, 0.));
      vec3 up = cross(front, right);
      return vec3(dot(right,p), dot(up,p), dot(front,p));
    }
    void main() {
      vec3 pos = project(rotatePart(position*.005) + vec3(part.zw,0.));
      N = project(rotatePart(normal));
      gl_Position = vec4((pos.xy-view.xy)*view.zw, -pos.z/180., 1.);
    }`;

  const fragment = `#version 300 es
    precision highp float;
    in vec3 N;
    uniform vec3 tint;
    out vec4 pixel;
    void main() {
      vec3 n = normalize(N);
      vec3 key = normalize(vec3(-.50, .60, .60));
      vec3 fill = normalize(vec3(.74, -.26, .52));
      vec3 rim = normalize(vec3(.22, .90, -.34));
      float light = .38 + .13*(n.y*.96+n.z*.24) +
        .54*max(0.,dot(n,key)) + .20*max(0.,dot(n,fill)) + .12*max(0.,dot(n,rim));
      float glint = pow(max(0.,dot(n,normalize(key+vec3(0.,0.,1.)))),42.);
      float edge = smoothstep(.0,.24,abs(n.z));
      vec3 color = tint*light + vec3(.29,.28,.27)*glint;
      pixel = vec4(mix(color*.58,color,edge),1.);
    }`;

  function shaders(gl) {
    const program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program, shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const uniforms = {};
    for (const key of ['view','side','part','tint']) uniforms[key] = gl.getUniformLocation(program, key);
    return uniforms;
  }

  function upload(gl, bytes, [offset, count, indices, length]) {
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, bytes.subarray(offset, indices), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.SHORT, false, 0, 0);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 3, gl.BYTE, true, 0, count*6);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, bytes.subarray(indices, indices + length*2), gl.STATIC_DRAW);
    return {vao, length};
  }

  const colors = [[.67,.72,.74], [.33,.58,.66], [.27,.35,.41], [.94,.53,.24]];

  window.createGripperScene = async function(jaws, gap, fallback) {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl2', {alpha:true, antialias:true});
    if (!gl) return null;
    const response = await fetch('assets/gripper-live.bin');
    if (!response.ok) throw Error('Gripper geometry unavailable');
    const raw = await response.arrayBuffer();
    const header = new DataView(raw);
    if (header.getUint32(0) !== 0x53534731) throw Error('Expected SSG1');
    const size = header.getUint32(4, true);
    const data = JSON.parse(new TextDecoder().decode(new Uint8Array(raw,8,size)));
    const payload = new Uint8Array(raw,8+size);
    const uniforms = shaders(gl);
    const models = jaws.map(jaw => {
      const key = jaw.dataset.gripper, model = data[key];
      for (const [i, expected] of gap[key].entries()) {
        if (Math.abs(solve(model,i).gap - expected) > .000501) throw Error('Unexpected C2 aperture');
      }
      model.parts = model.meshes.map(mesh => upload(gl,payload,mesh));
      return model;
    });

    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.CULL_FACE);
    const frame = jaws[0].parentNode.parentNode;
    canvas.className = 'gripper-scene';
    canvas.setAttribute('aria-hidden','true');
    frame.append(canvas);
    let width = 0, height = 0, pose = 0;
    function render(position) {
      pose = position;
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const values = {};
      for (const [i, model] of models.entries()) {
        const solution = solve(model,position);
        values[jaws[i].dataset.gripper] = solution.gap;
        const [x,y,span] = model.view;
        gl.viewport(i ? canvas.width-width : 0, 0, width, height);
        gl.uniform4f(uniforms.view,x,y,2*height/(span*width),2/span);
        for (const [k, mesh] of model.parts.entries()) {
          gl.bindVertexArray(mesh.vao);
          gl.uniform4fv(uniforms.part,solution.parts[k]);
          gl.uniform3fv(uniforms.tint,colors[k]);
          gl.frontFace(gl.CCW);
          gl.uniform1f(uniforms.side,1);
          gl.drawElements(gl.TRIANGLES,mesh.length,gl.UNSIGNED_SHORT,0);
          if (k === 0) continue;
          gl.frontFace(gl.CW);
          gl.uniform1f(uniforms.side,-1);
          gl.drawElements(gl.TRIANGLES,mesh.length,gl.UNSIGNED_SHORT,0);
        }
      }
      return values;
    }

    function resize() {
      const box = jaws[0].getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      width = Math.round(dpr * box.width);
      height = Math.round(dpr * box.height);
      canvas.width = Math.round(frame.getBoundingClientRect().width * dpr);
      canvas.height = height;
      canvas.style.height = box.height + 'px';
      render(pose);
    }
    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(jaws[0]);
    canvas.addEventListener('webglcontextlost', () => {
      observer.disconnect();
      canvas.remove();
      fallback();
    }, {once:true});
    return {render};
  };
})();
