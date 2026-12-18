/* WebGL2 viewer for hb_live_mesh.py. glTF source coordinates are recovered in
   millimetres. Each part is moved once, by its own transform in the solver. */
const {sin,cos,hypot,abs,max,min}=Math;
const I=[0,0,0,1,0,0,0];
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const unit=v=>{const s=hypot(...v)||1;return v.map(x=>x/s)};
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const rgb=h=>h.match(/../g).map(v=>parseInt(v,16)/255);
const tones={little:'e88139',ring:'259d78',middle:'407cc9'};
const shells=new Set(['body','palm','back_cover']);

export function point(q,[a,b,c]){
  const [x,y,z,w,i,j,k]=q;
  const u=2*(y*c-z*b),v=2*(z*a-x*c),s=2*(x*b-y*a);
  return [i+a+w*u+y*s-z*v,j+b+w*v+z*u-x*s,k+c+w*s+x*v-y*u];
}

function program(gl,vs,fs){
  const prog=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
    const shader=gl.createShader(type);
    gl.shaderSource(shader,'#version 300 es\nprecision highp float;\n'+src);
    gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(prog,shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(prog);
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
  const u={};
  for(let i=0;i<gl.getProgramParameter(prog,gl.ACTIVE_UNIFORMS);i++){
    const key=gl.getActiveUniform(prog,i).name;
    u[key]=gl.getUniformLocation(prog,key);
  }
  return {prog,u};
}

const modelVS=`
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
uniform vec4 orientation;
uniform vec4 box;
uniform vec3 offset,dx,dy,eye,origin;
uniform vec2 halfSize;
out vec3 n;
vec3 rot(vec3 v){
  vec3 t=2.*cross(orientation.xyz,v);
  return v+orientation.w*t+cross(orientation.xyz,t);
}
void main(){
  vec3 p=rot(position*box.w+box.xyz)+offset-origin;
  vec3 s=rot(normal);
  n=vec3(dot(s,dx),dot(s,dy),dot(s,eye));
  gl_Position=vec4(vec2(dot(p,dx),dot(p,dy))/halfSize,-dot(eye,p)/250.,1.);
}`;
const modelFS=`
in vec3 n;
uniform vec3 tint;
uniform float steel,partID;
out vec4 frag;
void main(){
  vec3 N=normalize(n);
  vec3 L=normalize(vec3(-.40,.73,.55));
  vec3 R=normalize(vec3(.75,.38,-.5));
  float a=max(dot(N,L),0.),b=max(dot(N,R),0.);
  float edge=pow(1.-abs(N.z),3.);
  float spec=pow(max(0.,dot(normalize(L+vec3(0,0,1)),N)),32.);
  float sky=pow(max(0.,dot(normalize(R+vec3(0,0,1)),N)),11.);
  vec3 base=tint*(.65+.40*a+.18*b+.08*N.y)+vec3(.018,.023,.029);
  vec3 col=base+(.16+.35*steel)*spec+.095*sky+edge*.05;
  frag=vec4(col,partID*.25);
}`;
const quadVS=`
out vec2 uv;
void main(){
  vec2 coord=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  uv=coord;
  gl_Position=vec4(coord*2.-1.,0.,1.);
}`;
// Sample depth in a spiral. The radius is tied to the current mm-to-pixel
// scale. All pixels, including the small projected shadow, use this frame.
const finishFS=`
in vec2 uv;
uniform sampler2D colors;
uniform highp sampler2D depths;
uniform vec2 pixel;
uniform float size;
out vec4 frag;
void main(){
  vec4 base=texture(colors,uv);
  float z=texture(depths,uv).x;
  vec3 paper=mix(vec3(.89,.892,.864),vec3(.979,.974,.955),uv.y);
  float ao=0.,line=0.,shadow=0.;
  float seed=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))*6.28;
  vec2 d=vec2(cos(seed),sin(seed));
  for(int i=0;i<18;i++){
    float f=(float(i)+.5)/18.;
    d=mat2(-.737,.676,-.676,-.737)*d;
    vec2 stepUV=d*pixel;
    if(z<1.){
      float radius=1.3+f*f*min(42.,size*3.);
      float diff=(z-texture(depths,uv+stepUV*radius).x)*500.;
      ao+=smoothstep(.10,1.2,diff*size/radius)*(1.-smoothstep(4.,13.,diff));
      if(i<6)line+=smoothstep(.8,3.,abs((z-texture(depths,uv+stepUV*1.45).r)*size*500.));
    }else{
      vec2 at=uv+(vec2(-.22,.65)+d*sqrt(f))*pixel*min(46.,size*4.8);
      shadow+=step(.001,texture(colors,at).a);
    }
  }
  vec3 outColor=z==1.?paper*(1.-.008*shadow):base.rgb*(1.-.037*ao-.034*line);
  frag=vec4(outColor,1.);
}`;

function tube(points,diameter){
  const verts=[],indices=[];
  const sides=8;
  let a;
  const pts=points.filter((p,i)=>!i||hypot(...sub(p,points[i-1]))>1e-5);
  pts.forEach((p,i)=>{
    const axis=unit(sub(pts[min(i+1,pts.length-1)],pts[max(i-1,0)]));
    if(!a)a=abs(axis[0])<.8?[1,0,0]:[0,1,0];
    const b=unit(cross(axis,a)); a=unit(cross(b,axis));
    for(let k=0;k<sides;k++){
      const angle=k*Math.PI*2/sides;
      const v=a.map((x,j)=>x*cos(angle)+b[j]*sin(angle));
      verts.push(...p.map((x,j)=>x+diameter*.5*v[j]),...v);
      if(i){
        const j=i*sides+k,l=i*sides+(k+1)%sides;
        indices.push(j-sides,l-sides,l,j-sides,l,j);
      }
    }
  });
  return [new Float32Array(verts),new Uint16Array(indices)];
}

export function renderer(canvas,gl,bytes,makeCords){
  const header=new DataView(bytes);
  if(header.getUint32(0,true)!==0x46546c67||header.getUint32(8,true)!==bytes.byteLength)throw Error('GLB');
  const n=header.getUint32(12,true);
  const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)));
  const first=n+28;
  const solid=program(gl,modelVS,modelFS),post=program(gl,quadVS,finishFS);
  const attr=(where,buffer,type,normalized,stride,offset)=>{
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    gl.enableVertexAttribArray(where);
    gl.vertexAttribPointer(where,3,type,normalized,stride,offset);
  };
  const vbo=gl.createBuffer(),ebo=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,vbo);
  gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(bytes,first),gl.STATIC_DRAW);
  // WebGL requires a separate index buffer. Pack only its index ranges.
  const indexData=new Uint8Array(bytes,first);
  let elementSize=0;
  const parts=doc.nodes.slice(1).map(node=>{
    const m=doc.meshes[node.mesh].primitives[0];
    const pos=doc.accessors[m.attributes.POSITION],norm=doc.accessors[m.attributes.NORMAL];
    const idx=doc.accessors[m.indices];
    const array=gl.createVertexArray();gl.bindVertexArray(array);
    attr(0,vbo,gl.SHORT,true,8,doc.bufferViews[pos.bufferView].byteOffset);
    attr(1,vbo,gl.BYTE,true,4,doc.bufferViews[norm.bufferView].byteOffset);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ebo);
    const view=doc.bufferViews[idx.bufferView],start=elementSize;
    elementSize+=(view.byteLength+3)&~3;
    const info=node.extras;
    const digit=['little','ring','middle'].indexOf(node.name.split('_')[0]);
    return {name:node.name,array,box:[...info.center,info.scale],metal:(info.steel||info.aluminum)?1:0,
            count:idx.count,type:idx.componentType,start,view,tint:rgb(info.color),digit};
  });
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,elementSize,gl.STATIC_DRAW);
  for(const {view,start} of parts)
    gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER,start,indexData.subarray(view.byteOffset,view.byteOffset+view.byteLength));
  gl.bindVertexArray(null);
  const lines=Array.from({length:3},()=>{
    const array=gl.createVertexArray();gl.bindVertexArray(array);
    const v=gl.createBuffer(),i=gl.createBuffer();
    attr(0,v,gl.FLOAT,false,24,0);attr(1,v,gl.FLOAT,false,24,12);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,i);
    return {array,v,i,box:[0,0,0,1],metal:0,digit:-1,type:gl.UNSIGNED_SHORT,start:0};
  });
  gl.bindVertexArray(null);
  const target=gl.createFramebuffer();
  const color=gl.createTexture(),depth=gl.createTexture();
  let width=0,height=0;
  function alloc(texture,attachment,internal,format,kind){
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texImage2D(gl.TEXTURE_2D,0,internal,width,height,0,format,kind,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    for(const t of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,t,gl.CLAMP_TO_EDGE);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,attachment,gl.TEXTURE_2D,texture,0);
  }
  function draw(angles,transforms,camera){
    const {yaw,pitch,view,zoom,pan}=camera;
    const dx=[-sin(yaw),cos(yaw),0],eye=[cos(yaw)*cos(pitch),sin(yaw)*cos(pitch),sin(pitch)];
    const dy=cross(eye,dx);
    const drive=view==='drive',inside=view==='inside';
    const host=canvas.getBoundingClientRect();
    if(!host.width||!host.height)return;
    const density=min(2.5,max(window.devicePixelRatio||1,1.65),1400/host.width);
    const w=Math.round(host.width*density),h=Math.round(host.height*density);
    gl.bindFramebuffer(gl.FRAMEBUFFER,target);
    if(w!==width||h!==height){
      canvas.width=width=w;canvas.height=height=h;
      alloc(color,gl.COLOR_ATTACHMENT0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE);
      alloc(depth,gl.DEPTH_ATTACHMENT,gl.DEPTH_COMPONENT24,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('framebuffer');
    }
    const origin=camera.origin??(drive?[17,-94,0]:inside?[8,-123,-15]:[0,-108,-9]);
    const narrow=width/height<1.25;
    const scale=(camera.scale??(drive?(narrow?61:46):inside?(narrow?168:137):max(154,214*height/width)))/zoom;
    const targetPoint=origin.map((x,i)=>x-(dx[i]*pan[0]+dy[i]*pan[1])*scale);
    const half=[scale*width/height/2,scale/2];
    gl.viewport(0,0,width,height);gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.useProgram(solid.prog);
    const u=solid.u;
    gl.uniform3fv(u.dx,dx);gl.uniform3fv(u.dy,dy);gl.uniform3fv(u.eye,eye);
    gl.uniform3fv(u.origin,targetPoint);gl.uniform2fv(u.halfSize,half);
    function part(p,q){
      gl.bindVertexArray(p.array);
      gl.uniform4fv(u.orientation,q.slice(0,4));
      gl.uniform4fv(u.box,p.box);gl.uniform3fv(u.offset,q.slice(4));
      gl.uniform3fv(u.tint,p.tint);gl.uniform1f(u.steel,p.metal);
      gl.uniform1f(u.partID,p.digit+2);
      gl.drawElements(gl.TRIANGLES,p.count,p.type,p.start);
    }
    for(const p of parts){
      if(camera.filter&&!camera.filter(p.name))continue;
      if(p.name==='back_cover'&&view!=='full')continue;
      if((inside||drive)&&shells.has(p.name))continue;
      if(drive&&p.digit>=0)continue;
      if(inside&&p.name.includes('_cover_'))continue;
      part(p,transforms[p.name]||I);
    }
    if(view!=='full'&&makeCords){
      const cords=makeCords(transforms);
      cords.forEach(({finger,diameter,points},idx)=>{
        const line=lines[idx];if(!line||points.length<2)return;
        const [verts,indices]=tube(points,diameter);
        gl.bindVertexArray(line.array);
        gl.bindBuffer(gl.ARRAY_BUFFER,line.v);
        gl.bufferData(gl.ARRAY_BUFFER,verts,gl.DYNAMIC_DRAW);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.DYNAMIC_DRAW);
        line.count=indices.length;line.tint=rgb(tones[finger]);part(line,I);
      });
    }
    gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.disable(gl.DEPTH_TEST);gl.useProgram(post.prog);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,color);gl.uniform1i(post.u.colors,0);
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,depth);gl.uniform1i(post.u.depths,1);
    gl.uniform2f(post.u.pixel,1/width,1/height);gl.uniform1f(post.u.size,height/scale);
    gl.drawArrays(gl.TRIANGLES,0,3);
    if(!transforms.lever_l1)return;
    const pin=sub(point(transforms.lever_l1,[23.175,-100.5,3.5]),targetPoint);
    return [50+50*dot(pin,dx)/half[0],50-50*dot(pin,dy)/half[1]];
  }
  function hit(x,y){
    const r=canvas.getBoundingClientRect(),px=new Uint8Array(4);
    gl.bindFramebuffer(gl.FRAMEBUFFER,target);
    gl.readPixels(Math.floor((x-r.left)*width/r.width),height-1-Math.floor((y-r.top)*height/r.height),
                  1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    return Math.round(px[3]/63.75)-2;
  }
  return {draw,hit};
}
