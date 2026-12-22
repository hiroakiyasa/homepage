import * as THREE from 'three';
import { OrbitControls } from '../vendor/OrbitControls.js';
import { Node, buildSculptedExterior, orientGeometry } from './hiace-exterior.js';
import { addMechanics } from './maintenance-mechanics.js?v=20261222-1';

/* One vehicle, two ways of being drawn. "Ink" is the blueprint drawing (flat blue, chalk outlines); the other is the real
   material. uScan is a world-space Z: everything in front of it is real, everything behind it is still a drawing.
   Each component also has its own uInk, so a system can wake up while the rest of the van stays on paper. */
const V = (a) => new THREE.Vector3(...a);
const rad = Math.PI / 180;
const VERT = [['#include <common>', '#include <common>\nvarying vec3 vMt;'], ['#include <project_vertex>', '#include <project_vertex>\nvMt=(modelMatrix*vec4(transformed,1.0)).xyz;']];
const PARS = `varying vec3 vMt;uniform float uScan,uInk,uHot,uShell,uTime;uniform vec3 uLens;
float mtLens(){return uLens.z>1.0?1.0-smoothstep(uLens.z-1.5,uLens.z,distance(gl_FragCoord.xy,uLens.xy)):0.0;}`;
const CUT = `if(uShell>.5&&mtLens()>.5)discard;`;
const FILL = `{float lens=mtLens(),scan=(1.0-smoothstep(uScan-.015,uScan+.015,vMt.z))*(1.0-lens);
float rim=pow(1.0-abs(dot(normalize(normal),normalize(vViewPosition))),2.4);
vec3 paper=mix(vec3(.082,.235,.455),vec3(.80,.90,1.0),clamp(rim*.85+.05+.05*normal.y,0.0,1.0));
gl_FragColor.rgb=mix(gl_FragColor.rgb,paper,max(scan,uInk));
gl_FragColor.a=mix(gl_FragColor.a,.04+.30*rim,uInk);
gl_FragColor.rgb+=vec3(1.0,.42,.12)*uHot*(.10+.75*rim)*(.8+.2*sin(uTime*4.0));
float edge=(vMt.z-uScan)/.045;gl_FragColor.rgb+=vec3(1.0,.52,.18)*exp(-edge*edge)*step(-2.9,uScan)*step(uScan,2.9);}`;
const LINE = `{float lens=mtLens(),scan=(1.0-smoothstep(uScan-.015,uScan+.015,vMt.z))*(1.0-lens);gl_FragColor.a*=max(max(scan,uInk*.55),uHot);}`;
const smooth = (k) => (a, b) => a + (b - a) * k;

export async function createScene(canvas, parts, onSelect) {
  const still = () => !document.documentElement.classList.contains('mo');
  const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.6));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .95;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 1, .04, 100);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.minDistance = 1.2;
  controls.maxDistance = 30;
  controls.enablePan = true;
  controls.maxPolarAngle = Math.PI;
  controls.autoRotateSpeed = .9;
  scene.add(new THREE.HemisphereLight(0xe9faff, 0x68766d, 2.6));
  for (const [pos, intensity] of [[[4,9,5],3.5],[[-6,3,1],2],[[0,-5,0],2]]) {
    const light = new THREE.DirectionalLight(0xffffff,intensity);
    light.position.set(...pos);scene.add(light);
    if(pos[1]===9){light.castShadow=true;light.shadow.mapSize.set(2048,2048);Object.assign(light.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:.1,far:25});light.shadow.bias=-.001;}
  }
  const envCanvas=document.createElement('canvas');envCanvas.width=512;envCanvas.height=256;
  const ctx=envCanvas.getContext('2d'),gradient=ctx.createLinearGradient(0,0,0,256);
  gradient.addColorStop(0,'#ffffff');gradient.addColorStop(.5,'#c8dfdf');gradient.addColorStop(1,'#657871');ctx.fillStyle=gradient;ctx.fillRect(0,0,512,256);ctx.fillStyle='#fff';ctx.fillRect(60,30,60,110);ctx.fillRect(340,30,90,110);
  const env=new THREE.CanvasTexture(envCanvas);env.mapping=THREE.EquirectangularReflectionMapping;env.colorSpace=THREE.SRGBColorSpace;scene.environment=env;
  const root=new THREE.Group();scene.add(root);
  const floor=new THREE.Mesh(new THREE.CylinderGeometry(3.65,3.7,.07,100),new THREE.MeshStandardMaterial({color:0x2b62a6,roughness:.9,transparent:true}));
  floor.position.y=-.047;floor.receiveShadow=true;scene.add(floor);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(3.63,.006,8,100),new THREE.MeshBasicMaterial({color:0xbfe0ff,transparent:true}));ring.rotation.x=Math.PI/2;ring.position.y=-.006;floor.add(ring);
  const N={root:new Node('root')};N.car=new Node('van',N.root);
  for(const key of ['fixed','walls','roof','hatch','slide','hatchWood','slideWood','seatCentreBack','wheels'])N[key]=new Node(key,N.car);
  await buildSculptedExterior(N);
  const convert=(node)=>{
    const group=new THREE.Group();group.name=node.name;group.position.set(...node.p);group.rotation.set(...node.r);group.scale.set(...node.s);
    for(const [mat,g] of node.buckets){
      if(!g.i.length)continue;
      orientGeometry(g);
      const buffer=new THREE.InterleavedBuffer(new Float32Array(g.v),8),geo=new THREE.BufferGeometry();
      geo.setAttribute('position',new THREE.InterleavedBufferAttribute(buffer,3,0));geo.setAttribute('normal',new THREE.InterleavedBufferAttribute(buffer,3,3));geo.setAttribute('uv',new THREE.InterleavedBufferAttribute(buffer,2,6));geo.setIndex(g.i);
      const material=new THREE.MeshStandardMaterial({color:new THREE.Color(...mat.color),roughness:mat.rough??.6,metalness:mat.metal??0,transparent:(mat.alpha??1)<1,opacity:mat.alpha??1,side:THREE.DoubleSide,depthWrite:(mat.alpha??1)>.95});
      material.userData.opacity=material.opacity;
      const mesh=new THREE.Mesh(geo,material);mesh.castShadow=mat.shadow!==false;mesh.receiveShadow=true;group.add(mesh);
    }
    for(const child of node.children)if(child!==N.cab)group.add(convert(child));
    return group;
  };
  const shell=new THREE.Group();root.add(shell);
  for(const key of ['fixed','walls','roof','hatch','slide'])shell.add(convert(N[key]));
  const wheels=convert(N.wheels);root.add(wheels);
  const materials={silver:0xabb9bc,dark:0x303a40,black:0x19232a,orange:0xd49b4b,yellow:0xf4ca40,red:0xc95a48,blue:0x5e919e};
  const mat=(color,metal=.45)=>new THREE.MeshStandardMaterial({color:materials[color]??color,roughness:.43,metalness:metal});
  const box=(parent,size,pos,color='silver',rotation=[0,0,0])=>{
    const mesh=new THREE.Mesh(new THREE.BoxGeometry(...size),mat(color));mesh.position.set(...pos);mesh.rotation.set(...rotation);mesh.castShadow=true;mesh.receiveShadow=true;parent.add(mesh);return mesh;
  };
  const cyl=(parent,r,length,pos,color='silver',axis='y',r2=r)=>{
    const mesh=new THREE.Mesh(new THREE.CylinderGeometry(r,r2,length,24),mat(color));mesh.position.set(...pos);if(axis==='x')mesh.rotation.z=Math.PI/2;if(axis==='z')mesh.rotation.x=Math.PI/2;mesh.castShadow=true;parent.add(mesh);return mesh;
  };
  const tube=(parent,points,r=.025,color='silver')=>{
    const curve=new THREE.CatmullRomCurve3(points.map(V));const mesh=new THREE.Mesh(new THREE.TubeGeometry(curve,40,r,8,false),mat(color));mesh.castShadow=true;parent.add(mesh);return mesh;
  };
  const torus=(parent,r,thickness,pos,color='silver',axis='z')=>{
    const mesh=new THREE.Mesh(new THREE.TorusGeometry(r,thickness,12,40),mat(color));mesh.position.set(...pos);if(axis==='x')mesh.rotation.y=Math.PI/2;if(axis==='y')mesh.rotation.x=Math.PI/2;parent.add(mesh);return mesh;
  };
  const chassis=new THREE.Group();root.add(chassis);
  for(const x of[-.59,.59])box(chassis,[.08,.13,4.68],[x,.36,0],'dark');
  for(const z of[-2.3,-1.4,-.4,.8,1.68,2.3])box(chassis,[1.35,.09,.09],[0,.36,z],'dark');
  const floorPanels=new THREE.Group();root.add(floorPanels);
  box(floorPanels,[1.73,.03,3.44],[0,.62,-.79],0xc7d2ce);
  for(let x=-.78;x<.8;x+=.09)box(floorPanels,[.018,.008,3.37],[x,.639,-.79],0xa8b6b5);
  const seats=new THREE.Group(),seatLid=new THREE.Group();root.add(seats,seatLid);seatLid.position.set(.26,.92,1.04);
  box(seatLid,[1.05,.05,.84],[0,0,.40],'dark');
  function seat(parent,x,z=0){
    box(parent,[.46,.12,.47],[x,.10,z+.39],0x434b50);box(parent,[.45,.55,.13],[x,.43,z+.13],0x434b50,[-.1,0,0]);box(parent,[.24,.18,.13],[x,.80,z+.08],0x434b50);
    for(const dx of[-.07,.07])cyl(parent,.008,.13,[x+dx,.68,z+.08]);
  }
  seat(seatLid,.25);seat(seatLid,-.22);
  seats.position.set(-.52,.92,1.04);seat(seats,0);
  const dash=new THREE.Group();root.add(dash);box(dash,[1.58,.18,.35],[0,1.21,2.1],'dark');torus(dash,.15,.015,[-.50,1.35,1.9],'black');
  // Vehicle coordinates: +X = vehicle left, +Z = front, +Y = up.
  const components=new Map();
  for(const p of parts){const group=new THREE.Group();group.name=p.id;group.position.set(...p.position);group.userData.base=group.position.clone();group.userData.part=p.id;components.set(p.id,group);root.add(group);}
  const g=id=>components.get(id);
  box(g('engine'),[.57,.43,.7],[0,-.10,0]);box(g('engine'),[.62,.075,.75],[0,.16,0],'dark');
  for(let z=-.28;z<=.3;z+=.14){box(g('engine'),[.60,.018,.014],[0,.203,z],0x7e8c91);for(const x of[-.27,.27])cyl(g('engine'),.017,.018,[x,.22,z]);}
  cyl(g('engine'),.05,.023,[.14,.218,.22],'black');box(g('engine'),[.46,.10,.56],[0,-.34,0],'black');
  const textCanvas=document.createElement('canvas');textCanvas.width=256;textCanvas.height=128;const tc=textCanvas.getContext('2d');tc.fillStyle='#263238';tc.fillRect(0,0,256,128);tc.fillStyle='#e1e9e7';tc.font='bold 38px sans-serif';tc.textAlign='center';tc.fillText('D-4D',128,74);const labelTexture=new THREE.CanvasTexture(textCanvas);labelTexture.colorSpace=THREE.SRGBColorSpace;const engineLabel=new THREE.Mesh(new THREE.PlaneGeometry(.30,.15),new THREE.MeshBasicMaterial({map:labelTexture}));engineLabel.rotation.x=-Math.PI/2;engineLabel.position.set(0,.21,-.04);g('engine').add(engineLabel);
  cyl(g('filter'),.08,.18,[0,0,0],'dark');cyl(g('filter'),.085,.02,[0,.10,0]);
  const belt=g('belt');for(const [x,y,r]of[[0,-.15,.12],[-.18,.16,.085],[.24,.11,.085],[.13,-.18,.07]]){cyl(belt,r,.04,[x,y,0],'black','z');cyl(belt,r*.45,.05,[x,y,.008]);}
  tube(belt,[[0,-.27,.026],[-.21,-.13,.026],[-.26,.16,.026],[-.18,.24,.026],[.24,.20,.026],[.33,.1,.026],[.2,-.22,.026],[0,-.27,.026]],.018,'black');
  for(const x of[-.04,.89]){cyl(g('mount'),.07,.09,[x,0,0],'black');box(g('mount'),[.16,.035,.22],[x,.07,0]);}
  cyl(g('air'),.17,.35,[0,0,0],'black','z');for(let z=-.16;z<.18;z+=.07)torus(g('air'),.17,.01,[0,0,z],'dark');tube(g('air'),[[0,.1,-.15],[0,.3,-.25],[-.36,.3,-.45]],.07,'black');
  torus(g('turbo'),.12,.068,[0,0,0]);cyl(g('turbo'),.085,.15,[0,0,.12],'silver','z');cyl(g('turbo'),.066,.154,[0,0,.13],'black','z');tube(g('turbo'),[[0,.12,0],[.03,.27,0],[.20,.30,.15]],.048);
  box(g('intercooler'),[.54,.09,.31],[0,0,0]);for(let z=-.13;z<.14;z+=.025)box(g('intercooler'),[.53,.012,.006],[0,.055,z],'dark');tube(g('intercooler'),[[-.29,0,0],[-.48,-.02,-.09],[-.48,-.27,-.2]],.048,'black');
  for(let i=0;i<4;i++){const z=-.24+i*.16;cyl(g('injector'),.02,.19,[0,0,z]);box(g('injector'),[.055,.05,.05],[0,.12,z],'black');tube(g('injector'),[[0,.09,z],[.09,.15,z],[.17,.1,z]],.007);cyl(g('glow'),.009,.085,[0,0,z]);}cyl(g('injector'),.028,.65,[.17,.10,0],'silver','z');
  box(g('scv'),[.15,.15,.17],[0,0,0]);cyl(g('scv'),.045,.09,[.11,0,0],'dark','x');tube(g('scv'),[[.06,.09,0],[.1,.18,-.1],[-.10,.3,-.26]],.009);
  cyl(g('fuel-filter'),.09,.19,[0,0,0]);cyl(g('fuel-filter'),.08,.04,[0,.13,0],'black');tube(g('fuel-filter'),[[0,.15,0],[.12,.17,0],[.13,.1,.35]],.013,'black');
  box(g('egr'),[.13,.11,.14],[0,0,0]);cyl(g('egr'),.06,.14,[0,.1,0],'black');for(let z=-.21;z<.3;z+=.15)tube(g('egr'),[[.08,0,z],[.16,-.05,z],[.18,-.16,z]],.029);
  box(g('egr-cooler'),[.13,.14,.34],[0,0,0]);tube(g('egr-cooler'),[[0,0,.17],[0,.15,.24],[.11,.15,.24]],.025);
  box(g('radiator'),[1.18,.48,.06],[0,0,0],'dark');for(let x=-.53;x<.55;x+=.03)box(g('radiator'),[.007,.43,.07],[x,0,0]);for(const x of[-.3,.3]){torus(g('radiator'),.19,.012,[x,0,-.08],'black');for(let i=0;i<7;i++)box(g('radiator'),[.06,.32,.018],[x,0,-.085],0x556166,[0,0,i*Math.PI/7]);}
  tube(g('radiator'),[[-.57,.18,0],[-.67,.17,-.10],[-.64,.20,-.47],[-.32,.13,-.61]],.04,'black');
  cyl(g('water-pump'),.095,.12,[0,0,0],'silver','z');cyl(g('water-pump'),.08,.04,[0,0,.09],'black','z');
  cyl(g('alternator'),.115,.19,[0,0,0],'silver','z');for(let a=0;a<Math.PI*2;a+=.4)box(g('alternator'),[.017,.055,.14],[Math.sin(a)*.10,Math.cos(a)*.10,0],'black',[0,0,-a]);cyl(g('alternator'),.065,.035,[0,0,.12],'black','z');
  box(g('battery'),[.24,.25,.30],[0,0,0],'black');box(g('battery'),[.25,.025,.31],[0,.14,0],'dark');box(g('battery'),[.07,.035,.09],[-.07,.17,.08],'red');box(g('battery'),[.05,.025,.06],[.07,.17,-.08]);tube(g('battery'),[[-.07,.18,.08],[-.12,.19,.17],[-.2,.1,.20]],.012,'red');
  cyl(g('starter'),.065,.22,[0,0,0],'dark','z');cyl(g('starter'),.04,.13,[.07,.04,0]);cyl(g('ac'),.09,.21,[0,0,0],'silver','z');cyl(g('ac'),.10,.04,[0,0,.14],'black','z');
  cyl(g('transmission'),.25,.21,[0,0,.33],'silver','z',.18);cyl(g('transmission'),.16,.70,[0,0,-.1],'silver','z',.10);box(g('transmission'),[.32,.055,.5],[0,-.13,0],'black');for(let z=-.32;z<.35;z+=.085)torus(g('transmission'),.15,.009,[0,0,z]);
  cyl(g('shaft'),.04,1.59,[0,0,0],'dark','z');for(const z of[-.74,.74]){cyl(g('shaft'),.075,.07,[0,0,z],'silver','z');box(g('shaft'),[.13,.065,.1],[0,0,z],'silver');}
  const diff=new THREE.Mesh(new THREE.SphereGeometry(.18,24,16),mat('dark'));diff.scale.set(1,.85,1.2);g('differential').add(diff);cyl(g('differential'),.055,1.5,[0,0,0],'dark','x');
  cyl(g('transfer'),.15,.25,[0,0,0]);tube(g('transfer'),[[0,0,0],[-.08,-.07,.3],[-.15,-.07,1.35]],.03,'dark');cyl(g('transfer'),.055,1.4,[.22,-.09,1.55],'dark','x');cyl(g('transfer'),.13,.20,[.22,-.09,1.55],'dark','z');
  cyl(g('dpr'),.16,.5,[0,0,0],'silver','z');for(const z of[-.25,.25])cyl(g('dpr'),.07,.12,[0,0,z],'silver','z',.16);for(const z of[-.2,.2])torus(g('dpr'),.165,.009,[0,0,z]);
  cyl(g('exhaust-valve'),.067,.12,[0,0,0],'silver','z');box(g('exhaust-valve'),[.12,.09,.09],[.09,.025,0],'black');
  box(g('exhaust-sensors'),[.085,.06,.05],[0,0,0],'black');for(const z of[-.13,.13])tube(g('exhaust-sensors'),[[0,-.02,z/3],[0,-.09,z],[.17,-.1,z]],.006,'dark');
  cyl(g('fuel-addition'),.02,.10,[0,0,0]);box(g('fuel-addition'),[.05,.045,.05],[0,.06,0],'black');
  box(g('scr'),[.30,.26,.39],[0,0,0],'dark');cyl(g('scr'),.04,.025,[0,.14,.10],'blue');
  cyl(g('exhaust'),.13,.57,[0,0,0],'silver','z');tube(g('exhaust'),[[0,0,-.28],[0,0,-.45],[-.23,0,-.63]],.045);tube(g('exhaust'),[[0,0,.28],[0,0,.54],[-.06,.02,.75],[-.06,.03,1.39]],.042);tube(g('dpr'),[[0,0,.30],[0,.1,.58],[0,.26,.88]],.045);
  box(g('tank'),[.52,.24,1.08],[0,0,0],'black');for(const z of[-.35,.35])box(g('tank'),[.54,.025,.045],[0,-.132,z]);
  for(const x of[0,-1.54]){cyl(g('brakes'),.205,.025,[x,0,0],'silver','x');box(g('brakes'),[.10,.18,.12],[x,.03,.16],'red');cyl(g('brakes'),.06,.08,[x,0,0],'dark','x');}
  cyl(g('steering'),.045,1.18,[0,0,0],'silver','x');for(const x of[-.50,.50]){for(let i=-3;i<4;i++)torus(g('steering'),.043,.007,[x+i*.015,0,0],'black','x');tube(g('steering'),[[x,0,0],[x*1.45,-.03,-.1]],.015);}
  for(const x of[0,1.3]){for(let i=0;i<4;i++)tube(g('suspension'),[[x,-.06+i*.01,-.58+i*.06],[x,-.11+i*.01,0],[x,-.06+i*.01,.58-i*.06]],.015,'dark');cyl(g('suspension'),.033,.34,[x,.07,0],'orange');}
  for(const x of[-.64,.64]){tube(chassis,[[x,.35,1.42],[x*.45,.32,1.65],[x,.35,1.95]],.032,'dark');cyl(chassis,.035,.30,[x,.49,1.64],'orange');tube(chassis,[[x,.31,1.62],[x,.32,.4]],.023,'dark');}
  const dipstick=new THREE.Group();dipstick.position.set(.26,.14,.14);g('engine').add(dipstick);cyl(dipstick,.004,.30,[0,-.10,0]);torus(dipstick,.028,.009,[0,.065,0],'yellow');
  const mechanics=addMechanics({root,components,wheels,chassis,box,cyl,tube,torus});

  /* ---------- two drawing styles, one set of uniforms ---------- */
  const U={uScan:{value:3},uLens:{value:new THREE.Vector3()},uTime:{value:0}};
  const zero={value:0},one={value:1};
  const dress=(material,own,frag)=>{
    material.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{uInk:zero,uHot:zero,uShell:zero},own);
      for(const [a,b] of VERT)s.vertexShader=s.vertexShader.replace(a,b);
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+PARS).replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n'+CUT).replace('#include <dithering_fragment>',frag+'\n#include <dithering_fragment>');};
    material.customProgramCacheKey=()=>frag===FILL?'mt-fill':'mt-line';
    material.polygonOffset=frag===FILL;material.polygonOffsetFactor=1;material.polygonOffsetUnits=1;
    return material;
  };
  const chalk=own=>dress(new THREE.LineBasicMaterial({color:0xd9ecff,transparent:true,opacity:.8,depthWrite:false}),own,LINE);
  // Crease edges, like THREE.EdgesGeometry, with numeric keys (0.1 mm grid): several times quicker on this many triangles.
  const creases=(geo,angle)=>{
    const at=geo.attributes.position,index=geo.index,limit=Math.cos(angle*rad),ids=new Map(),id=new Uint32Array(at.count),q=v=>Math.round(v*1e4)+65536;let next=0;
    for(let i=0;i<at.count;i++){const key=(q(at.getX(i))*131072+q(at.getY(i)))*131072+q(at.getZ(i));let n=ids.get(key);if(n===undefined)ids.set(key,n=next++);id[i]=n;}
    const open=new Map(),out=[],a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3();
    const line=(i,j)=>out.push(at.getX(i),at.getY(i),at.getZ(i),at.getX(j),at.getY(j),at.getZ(j));
    for(let i=0;i<index.count;i+=3){
      const v=[index.getX(i),index.getX(i+1),index.getX(i+2)],k=v.map(n=>id[n]);if(k[0]===k[1]||k[1]===k[2]||k[0]===k[2])continue;
      a.fromBufferAttribute(at,v[0]);b.fromBufferAttribute(at,v[1]).sub(a);c.fromBufferAttribute(at,v[2]).sub(a);const n=b.cross(c).normalize().clone();
      for(let e=0;e<3;e++){const f=(e+1)%3,back=k[f]*next+k[e],other=open.get(back);if(other){if(n.dot(other.n)<=limit)line(v[e],v[f]);open.set(back,null);}else{const key=k[e]*next+k[f];if(!open.has(key))open.set(key,{i:v[e],j:v[f],n});}}
    }
    for(const e of open.values())if(e)line(e.i,e.j);
    const made=new THREE.BufferGeometry();made.setAttribute('position',new THREE.Float32BufferAttribute(out,3));return made;
  };
  const later=[],empty=new THREE.BufferGeometry();
  const outline=(mesh,own,angle,wait)=>{const l=new THREE.LineSegments(wait?empty:creases(mesh.geometry,angle),chalk(own));if(wait)later.push(()=>{l.geometry=creases(mesh.geometry,angle);});l.raycast=()=>{};l.renderOrder=2;return l;};
  // Many small boxes and cylinders share a colour: join them, so the van needs fewer draw calls than before.
  const join=(group,own)=>{
    const sets=new Map();
    for(const child of [...group.children]){
      if(!child.isMesh){if(child.isGroup)join(child,own);continue;}
      if(child.userData.keep||!child.material.isMeshStandardMaterial){if(child.material.isMeshStandardMaterial)dress(child.material,own,FILL);continue;}
      const key=child.material.color.getHex()+'/'+child.material.metalness;
      if(!sets.has(key))sets.set(key,[]);sets.get(key).push(child);
    }
    for(const list of sets.values()){
      const p=[],n=[],index=[],v=new THREE.Vector3(),m3=new THREE.Matrix3();
      for(const mesh of list){
        mesh.updateMatrix();m3.getNormalMatrix(mesh.matrix);const geo=mesh.geometry,a=geo.attributes.position,b=geo.attributes.normal,start=p.length/3;
        for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i).applyMatrix4(mesh.matrix);p.push(v.x,v.y,v.z);v.fromBufferAttribute(b,i).applyMatrix3(m3).normalize();n.push(v.x,v.y,v.z);}
        for(let i=0;i<geo.index.count;i++)index.push(geo.index.getX(i)+start);
        group.remove(mesh);geo.dispose();
      }
      const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(p,3));geo.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));geo.setIndex(index);
      const material=dress(new THREE.MeshStandardMaterial({color:list[0].material.color,roughness:.43,metalness:list[0].material.metalness,transparent:true}),own,FILL);
      const mesh=new THREE.Mesh(geo,material);mesh.castShadow=mesh.receiveShadow=true;group.add(mesh,outline(mesh,own,46,true));
    }
  };
  const ink=new Map();
  for(const [id,group] of components){const own={uInk:{value:0},uHot:{value:0}};ink.set(id,own);join(group,own);}
  mechanics.cutaway(false);
  mechanics.wheelPivots.forEach(p=>p.children.forEach(m=>dress(m.material,ink.get('tyres'),FILL)));
  // Seats, floor and dashboard sit under the skin: the lens looks through them too.
  const cover=[floorPanels,seats,seatLid,dash],coverInk={uShell:one};cover.forEach(c=>join(c,coverInk));
  const skin=[],skinLines=new THREE.Group();
  shell.traverse(o=>{if(o.isMesh)skin.push(o);});
  const skinInk={uShell:one};
  for(const mesh of skin){dress(mesh.material,skinInk,FILL);mesh.updateWorldMatrix(true,false);const l=outline(mesh,skinInk,32);l.matrixAutoUpdate=false;l.matrix.copy(mesh.matrixWorld);skinLines.add(l);}
  root.add(skinLines);

  /* ---------- what runs through the van: schematic routes, drawn over the parts ---------- */
  const flows={};
  const flow=(key,points,color,{r=.017,speed=1,front=false}={})=>{
    const curve=new THREE.CatmullRomCurve3(points.map(V),false,'centripetal'),own={uA:{value:0},uC:{value:new THREE.Color(color).convertLinearToSRGB()},uL:{value:curve.getLength()},uT:{value:0}};
    const mesh=new THREE.Mesh(new THREE.TubeGeometry(curve,Math.max(24,points.length*12),r,7,false),new THREE.ShaderMaterial({uniforms:own,transparent:true,depthTest:false,depthWrite:false,
      vertexShader:'varying float vX;void main(){vX=uv.x;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
      fragmentShader:'uniform float uA,uL,uT;uniform vec3 uC;varying float vX;void main(){float s=fract(vX*uL*2.2-uT);float p=smoothstep(.25,.9,s)*(1.0-smoothstep(.93,1.0,s));gl_FragColor=vec4(mix(uC,vec3(1.0),p*.35),uA*(.5+.5*p));}'}));
    mesh.renderOrder=8;mesh.visible=false;mesh.raycast=()=>{};root.add(mesh);(flows[key]??=[]).push({mesh,own,speed,front});
  };
  const engineTop=[0,1.02,1.43];
  for(const x of[-.74,.74]){flow('power',[[0,.84,1.43],[0,.48,.40],[0,.39,-1.41],[x,.36,-1.41]],0xffa62b,{r:.022});flow('power',[[0,.84,1.43],[0,.48,.40],[-.22,.43,.03],[-.22,.37,1.7],[x,.36,1.7]],0xffd34d,{r:.022,front:true});}
  flow('oil',[[.02,.50,1.40],[.10,.56,1.62],[.30,.55,1.52],[.38,.56,1.36],[.36,.68,1.34],[.18,.78,1.30],[0,.78,1.20],[0,.78,1.66]],0xffb52e);
  flow('oil',[[.18,.78,1.30],[.20,.98,1.32],...[engineTop],[-.10,1.04,1.66]],0xffb52e);flow('oil',[[-.10,1.04,1.66],[-.27,.92,1.62],[-.26,.60,1.52],[.02,.50,1.40]],0xffb52e,{r:.008,speed:.7});
  flow('water',[[.18,.70,1.88],[.24,.72,1.62],[.22,.80,1.16],[.10,.98,1.12],[-.05,1.05,1.40],[-.30,.92,1.82],[-.55,.84,2.30]],0x57d6ff);
  flow('water',[[-.55,.84,2.36],[0,.72,2.38],[.52,.48,2.36],[.40,.46,2.16],[.18,.70,1.92]],0x57d6ff);
  flow('intake',[[.60,.72,2.30],[.60,.70,1.98],[.28,1.02,1.70],[-.30,.98,1.62],[-.48,.72,1.50],[-.30,1.06,1.76],[0,1.02,1.65],[.28,.92,1.56],[.05,.98,1.43]],0xa9f3ff,{r:.024});
  flow('exhaust',[[-.05,.96,1.40],[-.36,.84,1.40],[-.48,.70,1.40],[-.50,.46,.95],[-.48,.34,.30],[-.48,.34,-.30],[-.46,.32,-.62],[-.48,.28,-1.10],[-.48,.28,-1.85],[-.70,.30,-2.55]],0xff7d6b,{r:.026});
  flow('start',[[.67,1.02,.98],[.52,1.06,.86],[.10,.86,.80],[-.24,.70,.88],[-.30,.64,.97],[-.12,.68,1.12]],0xe9ff70,{speed:1.6});
  flow('charge',[[-.37,.62,1.83],[-.44,.84,1.62],[-.40,.98,1.10],[.10,1.02,.82],[.52,1.06,.86],[.67,1.02,.98]],0x9dff9d,{speed:1.2});

  /* ---------- where the camera looks and how the van is dressed ---------- */
  const BASE={ghost:0,lines:.0,scan:-3,lift:0,open:0,explode:0,floor:0,cover:0,internal:0,dormant:0,power:0,oil:0,water:0,intake:0,exhaust:0,start:0,charge:0,burn:0,lens:0};
  const VIEWS={exterior:{ghost:1,floor:1,cover:1},engine:{ghost:.07,lines:.5,open:1,cover:1},underbody:{},xray:{ghost:.10,lines:.55},explode:{open:1,explode:1,cover:1}};
  const sph=(p,t)=>{const v=V(p).sub(V(t));return{az:Math.atan2(v.x,v.z)/rad,el:Math.asin(v.y/v.length())/rad,d:v.length(),t};};
  const poses={exterior:sph([7,3.65,8],[0,.95,0]),engine:sph([4.5,4,5],[0,.82,1.45]),underbody:sph([3.2,-4.5,4.7],[0,.36,0]),xray:sph([6,3.3,7],[0,.7,0]),explode:sph([7,4.6,8],[0,.7,0])};
  let running=!still(),motionSpeed=1,is4wd=true,internalView=false,active='engine',view='exterior',available=parts,allPins=false,currentStep=-1,powerOn=false,picked=false;
  let tour=null,toolPose=poses.exterior,manual=false,dragging=false,snapNext=true,awake=0,brake=false,steer=0,held=null,spin=1,hideFront=false;
  const now={...BASE,ghost:1,scan:3},cam={az:40,el:14,d:10,t:[0,.9,0]},area={cx:.5,cy:.5,w:1,h:1};let areaGoal={...area};
  const wake=(ms=2600)=>{awake=Math.max(awake,performance.now()+ms);};
  const internalIds=['engine','block','head','gasket','crank','cam','timing','oil-pump','injector','glow','ignition'];
  const go=pose=>{toolPose=pose;manual=false;controls.autoRotate=false;wake();};
  const lookNow=()=>tour?{...BASE,...tour.look}:{...BASE,...VIEWS[view],internal:internalView&&view==='engine'?1:0,power:powerOn&&view!=='exterior'?1:0,burn:internalView?1:0,dormant:picked&&!powerOn&&!internalView&&view!=='exterior'?1:0,...(internalView&&view==='engine'?{ghost:0,lines:0,cover:0}:picked&&active!=='engine'?{cover:0}:{})};
  function setCutaway(on){internalView=on;document.getElementById('engine-cutaway').setAttribute('aria-pressed',String(on));if(on){powerOn=false;document.getElementById('power-flow').setAttribute('aria-pressed','false');setView('engine');go(sph([1.7,1.65,3.1],[0,.88,1.43]));}wake();}
  const pins=document.getElementById('hotspots'),pinMap=new Map(),lineMap=new Map();
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.classList.add('hotspot-lines');svg.setAttribute('aria-hidden','true');pins.append(svg);
  for(const p of parts){const line=document.createElementNS('http://www.w3.org/2000/svg','line');svg.append(line);lineMap.set(p.id,line);}
  for(const p of parts){const b=document.createElement('button');b.type='button';b.className='hotspot';b.hidden=true;b.dataset.recordPartId=p.id;b.setAttribute('aria-label',p.name+'を選ぶ');const n=document.createElement('b');n.textContent=String(parts.indexOf(p)+1).padStart(2,'0');const t=document.createElement('span');t.textContent=p.name;b.append(n,t);b.addEventListener('click',()=>onSelect(p.id));pins.append(b);pinMap.set(p.id,b);}
  function setView(key){view=key;currentStep=-1;picked=false;document.getElementById('explore').dataset.view=key;go(poses[key]);document.querySelectorAll('button[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===key)));document.getElementById('view-label').textContent=({exterior:'01 / 外観',engine:'02 / 座席下点検口',underbody:'03 / 床下',xray:'04 / 透視',explode:'05 / 配置を分解'})[key];}
  function select(id,focus=true){active=id;currentStep=-1;pinMap.forEach((b,k)=>b.classList.toggle('active',k===id));if(focus){const p=parts.find(p=>p.id===id);setView(p.view);picked=true;const at=components.get(id).userData.base,offset=p.view==='engine'?[3.0,2.3,3.2]:[3.0,-2.7,3.1];go(sph(at.clone().add(V(offset)).toArray(),at.toArray()));}wake();}
  function configure(list,engine){available=list;is4wd=list.some(p=>p.id==='transfer');mechanics.configure(engine);tc.clearRect(0,0,256,128);tc.fillStyle='#263238';tc.fillRect(0,0,256,128);tc.fillStyle='#e1e9e7';tc.fillText(engine==='gas'?'VVT-i':'D-4D',128,74);labelTexture.needsUpdate=true;wake();}

  /* The canvas may be a window onto a larger stage (docked on phones). The projection always belongs to the full stage, so docking never jumps. */
  const ruler=document.querySelector('.mt-ruler');let W=1,H=1,cw=1,ch=1;
  function resize(){const rect=canvas.parentElement.getBoundingClientRect();if(!rect.width||!rect.height)return;const full=canvas.closest('.is-free')||!ruler?rect:ruler.getBoundingClientRect();if(rect.width!==cw||rect.height!==ch){cw=rect.width;ch=rect.height;renderer.setSize(cw,ch,false);}W=cw;H=Math.max(ch,full.height);wake();frame(performance.now(),true);}
  const lens={x:0,y:0,r:0,to:null};
  const ray=new THREE.Raycaster(),mouse=new THREE.Vector2();let down=null;
  controls.addEventListener('start',()=>{manual=true;dragging=true;wake();});controls.addEventListener('end',()=>{dragging=false;wake();});
  canvas.style.touchAction='pan-y';
  canvas.addEventListener('wheel',e=>{controls.enableZoom=Boolean(canvas.closest('.is-free'))||e.ctrlKey||e.metaKey;},{capture:true,passive:true});
  canvas.addEventListener('pointerdown',e=>{controls.enableZoom=true;down=[e.clientX,e.clientY];wake();},{capture:true});
  canvas.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5||now.ghost>.5)return;const rect=canvas.getBoundingClientRect();mouse.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);ray.setFromCamera(mouse,camera);const hits=ray.intersectObjects([...components.values()].filter(o=>o.visible),true);if(hits[0]){let object=hits[0].object;while(object&&!object.userData.part)object=object.parent;if(object)onSelect(object.userData.part);}});
  let inView=true;new IntersectionObserver(([entry])=>{inView=entry.isIntersecting;if(inView)wake();}).observe(canvas);
  const ball=new THREE.Spherical(),eye=new THREE.Vector3();
  const CATEGORY={engine:[0,.4,0],intake:[.52,.28,.1],cooling:[-.5,.15,.48],drive:[0,-.45,0],exhaust:[-.5,-.1,0],chassis:[.2,-.15,0]};
  const MAJOR=['engine','transmission','differential','dpr','battery','radiator','brakes','tank','turbo'],WIDE=MAJOR.slice(0,6);
  let last=performance.now(),wasFloor=-1,ghostWas=-1,shadowTick=0,frames=0;
  function frame(time,once){
    if(!once)raf=requestAnimationFrame(frame);
    const dt=Math.max(0,Math.min((time-last)/1000,.05));last=time;
    if(!once&&(document.hidden||!inView||(!running&&time>awake&&!controls.autoRotate)))return;
    const snap=still()||snapNext,look=lookNow(),mixTo=smooth(snap?1:1-Math.exp(-dt*6.5));let moving=0;
    for(const key in BASE){const was=now[key];now[key]=key==='internal'?look.internal:mixTo(was,look[key]);moving+=Math.abs(was-now[key]);}
    for(const key in area)area[key]=mixTo(area[key],areaGoal[key]);
    U.uTime.value=time/1000%1000;U.uScan.value=now.scan;

    // camera: follows the page until a hand takes it, and comes back when the page moves on
    const pose=tour?tour.pose:toolPose,fit=Math.max(.92/area.h,1.12/(area.w*W/H));
    if(!manual){const turn=((pose.az-cam.az+540)%360+360)%360-180;cam.az=mixTo(cam.az,cam.az+turn);cam.el=mixTo(cam.el,pose.el);cam.d=mixTo(cam.d,pose.d*fit);cam.t=cam.t.map((v,i)=>mixTo(v,pose.t[i]));
      ball.set(cam.d,(90-cam.el)*rad,cam.az*rad);controls.target.set(...cam.t);camera.position.setFromSpherical(ball).add(controls.target);}
    camera.aspect=W/H;camera.setViewOffset(W,H,(.5-area.cx)*W,(.5-area.cy)*H,cw,ch);
    controls.update(dt);
    if(manual){eye.copy(camera.position).sub(controls.target);ball.setFromVector3(eye);cam.az=ball.theta/rad;cam.el=90-ball.phi/rad;cam.d=ball.radius;cam.t=controls.target.toArray();}
    snapNext=false;

    // moving parts
    if(held!==null)mechanics.set(held);
    mechanics.update(dt,running&&held===null,motionSpeed*spin,{brake,steer,burn:now.burn,snap});
    const phase=mechanics.state().phase;
    for(const key in flows)for(const f of flows[key]){const a=now[key]*(f.front&&(!is4wd||hideFront)?0:1);f.mesh.visible=a>.01;f.own.uA.value=a;f.own.uT.value=(key==='start'?time/420:phase*.19)*f.speed;}

    const internal=now.internal>.5,focus=tour?tour.focus:null;
    const lidOpen=!tour&&active==='engine'&&currentStep===3?0:now.open;
    seatLid.rotation.x=-lidOpen*1.5;
    dipstick.position.y=mixTo(dipstick.position.y,!tour&&active==='engine'&&currentStep===2?.45:.14);
    const skinOn=now.ghost>.008&&!internal;shell.visible=skinOn;shell.position.y=now.lift;skinLines.position.y=now.lift;
    if(Math.abs(now.ghost-ghostWas)>.0005){ghostWas=now.ghost;for(const o of skin){const own=o.material.userData.opacity;o.material.transparent=now.ghost<.995||own<1;o.material.opacity=own*now.ghost;o.material.depthWrite=now.ghost>.95&&own>.95;o.castShadow=now.ghost>.9;}}
    const lineA=Math.max(now.lines,now.ghost>.95?1:0);skinLines.visible=lineA>.01&&!internal;
    skinInk.uInk??={value:0};
    for(const l of skinLines.children)l.material.opacity=.62*lineA;
    skinLineInk.value=now.ghost>.95?0:1.8;
    floor.visible=now.floor>.01;floor.material.opacity=now.floor*.55;ring.material.opacity=now.floor;
    floorPanels.visible=dash.visible=now.ghost>.95;seats.visible=seatLid.visible=now.cover>.4&&!internal;
    const lensOn=lens.r>1,inside=now.ghost<.95||lensOn;
    for(const p of parts){
      const group=components.get(p.id),own=ink.get(p.id),here=available.some(a=>a.id===p.id)&&!(hideFront&&(p.drive==='4wd'));
      group.visible=here&&inside&&(internal?internalIds.includes(p.id)&&p.id!=='engine':!['crank','cam','gasket'].includes(p.id)||(picked&&active===p.id&&!tour));
      const on=focus?focus.includes(p.id):p.id===active;
      own.uInk.value=mixTo(own.uInk.value,internal||on?0:now.dormant);
      own.uHot.value=mixTo(own.uHot.value,!tour&&on&&picked?(currentStep>=0?1:.7):0);
      const solid=own.uInk.value<.5;group.userData.solid!==solid&&(group.userData.solid=solid,group.traverse(o=>{if(o.isMesh&&o.material.isMeshStandardMaterial&&!(internal&&o.material.wireframe)){o.material.depthWrite=solid;o.renderOrder=solid?0:1;}}));
      group.position.copy(group.userData.base);const c=CATEGORY[p.category],e=now.explode*(tour?.spread??1);group.position.x+=c[0]*e+(p.id==='steering'?mechanics.state().steer*.12:0);group.position.y+=c[1]*e;group.position.z+=c[2]*e;
    }
    mechanics.wheelPivots.forEach(p=>{p.visible=!internal&&!p.userData.off;p.children.forEach(m=>{m.material.transparent=true;m.material.depthWrite=ink.get('tyres').uInk.value<.5;});});
    if(internal!==mechanics.state().internal)mechanics.cutaway(internal);

    // the lens: device pixels, origin at the bottom left
    const ratio=renderer.getPixelRatio();if(lens.to){const k=snap?1:1-Math.exp(-dt*12);lens.x+=(lens.to[0]-lens.x)*k;lens.y+=(lens.to[1]-lens.y)*k;}
    lens.r=mixTo(lens.r,now.lens*lens.size);U.uLens.value.set(lens.x*ratio,(ch-lens.y)*ratio,lens.r*ratio);

    label();
    if(!once)for(const end=performance.now()+3;later.length&&performance.now()<end;)later.shift()();
    if((now.floor>.02&&now.scan<2.9||now.ghost<.95)&&(moving>.0005||wasFloor!==floor.visible)&&++shadowTick%2===0)renderer.shadowMap.needsUpdate=true;wasFloor=floor.visible;
    if(moving>.0005)wake(400);
    renderer.render(scene,camera);frames++;
    api.onframe?.({phase,lens,cam});
  }
  const skinLineInk={value:0};for(const l of skinLines.children)l.material.onBeforeCompile=(f=>s=>{f(s);s.uniforms.uInk=skinLineInk;})(l.material.onBeforeCompile);
  const spot=new THREE.Vector3();
  function label(){
    const used=[],named=tour?tour.labels:null,edge=api.clip||[0,0,cw,ch];
    for(const p of parts){const group=components.get(p.id),b=pinMap.get(p.id),line=lineMap.get(p.id);line.style.display='none';
      const shown=named?named.includes(p.id)&&group.visible&&!manualHide():group.visible&&view!=='exterior'&&!internalView&&(view!=='engine'||p.view==='engine')&&(allPins||p.id===active||(!picked&&MAJOR.includes(p.id)));
      if(b.hidden!==!shown)b.hidden=!shown;if(!shown)continue;
      spot.copy(group.position).project(camera);const px=(spot.x*.5+.5)*cw,py=(-spot.y*.5+.5)*ch,verbose=named||p.id===active||(!api.sparse&&WIDE.includes(p.id)),half=verbose?80:18;
      if(spot.z>1||spot.z<-1||px<edge[0]+half||px>edge[2]-half||py<edge[1]+24||py>edge[3]-24){b.hidden=true;continue;}
      b.classList.toggle('compact',!verbose);const width=verbose?160:32;let y=named?py-46:py;for(let n=0;n<8&&used.some(r=>Math.abs(px-r.x)<(width+r.w)/2&&Math.abs(y-r.y)<38);n++)y+=named?-39:39;
      if(y<edge[1]+20||y>edge[3]-20){b.hidden=true;continue;}used.push({x:px,y,w:width});b.style.transform=`translate(${px.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`;
      if(Math.abs(y-py)>5){line.style.display='';line.setAttribute('x1',px);line.setAttribute('x2',px);line.setAttribute('y1',py);line.setAttribute('y2',y);}
    }
  }
  const manualHide=()=>false;
  let raf=0;lens.size=120;
  const api={setView,select,configure,motion(on){running=on;if(on)held=null;wake();},speed(value){motionSpeed=value;wake();},cutaway:setCutaway,
    step(index){if(index===0||view==='exterior'){const was=picked;setView(parts.find(p=>p.id===active).view);if(was)select(active);}currentStep=index;wake();},
    showAllPins(on){allPins=on;if(view==='exterior')setView('xray');wake();},power(on){powerOn=on;if(on)setView('underbody');wake();},
    rotate(on){controls.autoRotate=on&&!still();if(on)manual=true;wake();},reset(){powerOn=false;internalView=false;document.getElementById('power-flow').setAttribute('aria-pressed','false');setView('exterior');},
    /* page-driven part: tour({pose,look,focus,labels}) or tour(null) for the tool state */
    tour(next){if(Boolean(next)!==Boolean(tour))manual=false;tour=next;wake();},release(){if(manual&&!dragging&&!controls.autoRotate){manual=false;wake();}},isManual:()=>manual,
    area(next,snapIt){areaGoal=next;if(snapIt)Object.assign(area,next);wake();},lens(at,size){if(size)lens.size=size;if(at){if(lens.to&&!size&&Math.hypot(at[0]-lens.to[0],at[1]-lens.to[1])<.01)return;if(!lens.to){[lens.x,lens.y]=at;}lens.to=at;}wake();},
    zoom(k){manual=true;controls.enableZoom=true;eye.copy(camera.position).sub(controls.target).multiplyScalar(k).clampLength(1.2,30);camera.position.copy(eye).add(controls.target);wake();},
    pedal(on){brake=on;wake(4000);},steer(value){steer=value;wake();},hold(value){held=value;wake();},spin(value){spin=value;wake();},twoWheel(on){hideFront=on;wake();},wake,snap(){snapNext=true;wake();},
    anchor(id){spot.copy(components.get(id).position).project(camera);return[(spot.x*.5+.5)*cw,(-spot.y*.5+.5)*ch];},
    /* scripts/maintenance/capture.py: one component on a clear background, for the parts list */
    portrait(id,size=228){while(later.length)later.shift()();cancelAnimationFrame(raf);const hidden=[];root.traverse(o=>{if(o!==root&&o.parent===root&&o.visible){o.visible=false;hidden.push(o);}});floor.visible=false;
      const wheel=id==='tyres'?mechanics.wheelPivots[2]:null,o=wheel||components.get(id);o.visible=true;o.traverse(c=>{c.visible=true;c.receiveShadow=false;if(c.isMesh&&c.material.isMeshStandardMaterial){c.material.wireframe=false;c.material.opacity=1;c.material.depthWrite=true;}});
      ink.get(id).uInk.value=0;ink.get(id).uHot.value=0;U.uScan.value=-3;U.uLens.value.z=0;const bounds=new THREE.Box3().setFromObject(o),centre=bounds.getCenter(new THREE.Vector3()),r=bounds.getSize(new THREE.Vector3()).length()/2;
      camera.clearViewOffset();camera.aspect=1;camera.position.set(1,.75,1.15).normalize().multiplyScalar(r/Math.sin(19*rad)*.96).add(centre);camera.lookAt(centre);camera.updateProjectionMatrix();renderer.setPixelRatio(1);renderer.setSize(size,size,false);renderer.render(scene,camera);const url=canvas.toDataURL('image/png');hidden.forEach(h=>h.visible=true);return url;},
    pick(id){active=id;pinMap.forEach((b,k)=>b.classList.toggle('active',k===id));},
    getState(){return{view,active,opening:now.open,running,motionSpeed,is4wd,manual,tour:Boolean(tour),look:{...now},camera:{...cam},dashboardVisible:dash.visible,batteryPosition:g('battery').userData.base.toArray(),enginePosition:g('engine').userData.base.toArray(),parts:available.length,meshes:renderer.info.render.calls,triangles:renderer.info.render.triangles,frames,...mechanics.state()};}};
  const ro=new ResizeObserver(resize);ro.observe(canvas.parentElement);if(ruler)ro.observe(ruler);resize();
  raf=requestAnimationFrame(frame);
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();cancelAnimationFrame(raf);document.documentElement.dataset.sceneReady='fallback';document.getElementById('fallback').hidden=false;canvas.hidden=true;pins.hidden=true;});
  document.getElementById('explore').dataset.view='exterior';
  return api;
}
