'use strict';
/* BuddyTalk page. No dependencies, no sound, nothing is recorded or sent. Scroll is never taken over: the pinned part is
   position:sticky. One rAF loop, asleep when nothing is visible that moves. The partners are the app's own art, composed
   (body pose, eyes, mouth shape) and warped on the GPU with the same method as the app: the head turns inside its outline. */
(() => {
  const root = document.documentElement, main = document.querySelector('.bt');
  if (!main) return;
  const $ = (s, p = main) => p.querySelector(s), $$ = (s, p = main) => [...p.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, t) => a + (b - a) * t, smooth = t => t * t * (3 - 2 * t);
  const moving = () => root.classList.contains('mo');
  const DIR = '/assets/buddytalk-motion/';
  const used = {};
  const tried = demo => { if (used[demo]) return; used[demo] = 1; if (typeof window.gtag === 'function') window.gtag('event', 'buddytalk_demo_use', { app: 'buddytalk', demo }); };

  /* ---------- the partners' art ---------- */
  const EYES = ['open', 'blink', 'blinkHalf', 'smile', 'laugh', 'surprised', 'thinking'];
  const MOUTHS = ['sil', 'PP', 'FF', 'TH', 'SS', 'RR', 'aa', 'E', 'I', 'O', 'U', 'smile', 'laugh', 'surprised', 'thinking', 'listening'];
  const ART = {
    f: { w: 720, h: 778, eyes: [178, 167, 345, 146], mouth: [159, 277, 383, 183], head: [355, 245, 118, 140], neck: [355, 425, 372, 450], look: [301, 258, 400, 247], iris: 17, shoulder: 470, brow: 34 },
    m: { w: 720, h: 647, eyes: [217, 77, 273, 144], mouth: [219, 196, 270, 182], head: [352, 165, 112, 140], neck: [340, 330, 290, 345], look: [314, 175, 392, 181], iris: 13, shoulder: 390, brow: 26 },
  };
  const FACE = { idle: ['sil', 'open'], talk: ['sil', 'open'], listen: ['listening', 'open'], think: ['thinking', 'thinking'], happy: ['smile', 'smile'], cheer: ['laugh', 'laugh'], surprised: ['surprised', 'surprised'] };
  const pictures = new Map();
  const picture = name => {  // one download per picture, shared by every partner on the page
    if (!pictures.has(name)) { const im = new Image(); im.decoding = 'async'; im.src = `${DIR}${name}.webp`; const e = { im, ok: false }; e.job = im.decode().then(() => { e.ok = true; }).catch(() => { /* the still portrait stays */ }); pictures.set(name, e); }
    return pictures.get(name);
  };

  /* ---------- the warp (WebGL): a port of the app's src/partner/warp.ts ---------- */
  const gl3 = (() => {
    const c = document.createElement('canvas'), gl = c.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: false });
    if (!gl) return null;
    const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
    const FS = `precision highp float;uniform sampler2D image;uniform vec2 size,art;uniform vec4 head,neck,eyes,face,headA,bodyA,body;uniform float zoom;
      float ss(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}
      vec2 rot(vec2 p,vec2 c,float a){float s=sin(a),o=cos(a);vec2 d=p-c;return c+vec2(d.x*o-d.y*s,d.x*s+d.y*o);}
      vec2 fwd(vec2 a){float wh=1.-ss(neck.z,neck.w,a.y);vec2 n=(a-head.xy)/head.zw;float r2=dot(n,n);float bulge=r2<1.?ss(0.,1.,1.-r2):0.;vec2 h=a;
        h.x+=wh*headA.x*head.z*(.62*bulge+.1);h.y-=wh*headA.y*head.w*(.42*bulge+.06);
        float sg=face.x*1.15;vec2 dl=a-eyes.xy,dr=a-eyes.zw;float g=exp(-dot(dl,dl)/(2.*sg*sg))+exp(-dot(dr,dr)/(2.*sg*sg));h+=g*vec2(face.y,-face.z)*face.x*.42;
        vec2 bl=vec2((a.x-eyes.x)/(face.x*3.2),(a.y-(eyes.y-body.w))/(face.x*1.3)),br=vec2((a.x-eyes.z)/(face.x*3.2),(a.y-(eyes.w-body.w))/(face.x*1.3));h.y-=face.w*(exp(-dot(bl,bl))+exp(-dot(br,br)));
        float hw=ss(.5,1.,r2)*(1.-ss(1.9,2.8,r2))*wh;h.x+=headA.w*head.z*hw;h=rot(h,neck.xy,headA.z*wh);
        float rise=1.-ss(body.y,body.z,h.y);h.y-=bodyA.z*2.4*rise;float chest=ss(neck.w,body.y+40.,h.y)*(1.-ss(body.z*.8,body.z,h.y));h.x+=(h.x-body.x)*bodyA.z*.006*chest;
        h=rot(h,vec2(body.x,body.z*1.7),bodyA.y);h.x+=bodyA.x*(1.-.6*ss(body.y,body.z,h.y));h.y+=bodyA.w;return vec2(body.x,body.z)+(h-vec2(body.x,body.z))*(1.+zoom);}
      void main(){vec2 q=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y)*art/size,a=q;for(int i=0;i<3;i++)a=q-(fwd(a)-a);vec2 u=a/art;
        gl_FragColor=(u.x<0.||u.y<0.||u.x>1.||u.y>1.)?vec4(0.):texture2D(image,u);}`;
    const prog = gl.createProgram();
    for (const [type, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return null; gl.attachShader(prog, s); }
    gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(prog, 'p'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    const u = {}; for (const n of ['size', 'art', 'head', 'neck', 'eyes', 'face', 'headA', 'bodyA', 'body', 'zoom']) u[n] = gl.getUniformLocation(prog, n);
    let lost = false; c.addEventListener('webglcontextlost', () => { lost = true; });
    return {
      get lost() { return lost; },
      texture(src, old) {
        const t = old || gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
        if (!old) for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
        return t;
      },
      draw(tex, art, m, w, h) {
        if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); }
        gl.viewport(0, 0, w, h); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform2f(u.size, w, h); gl.uniform2f(u.art, art.w, art.h);
        gl.uniform4fv(u.head, art.head); gl.uniform4fv(u.neck, art.neck); gl.uniform4fv(u.eyes, art.look);
        gl.uniform4f(u.face, art.iris, m.gx, m.gy, m.brow * art.iris * .32); gl.uniform4f(u.headA, Math.sin(m.yaw), Math.sin(m.pitch), m.roll, m.hair);
        gl.uniform4f(u.bodyA, m.turn * art.w * .1, -m.lean, m.breath, m.dip * art.h); gl.uniform4f(u.body, art.neck[0], art.shoulder, art.h, art.brow); gl.uniform1f(u.zoom, m.zoom * .022);
        gl.drawArrays(gl.TRIANGLES, 0, 3); return c;
      },
    };
  })();

  /* ---------- English text to mouth shapes: the app's spelling rules, shortened ---------- */
  const DI = { th: 'TH', sh: 'SS', ch: 'SS', ph: 'FF', ck: 'TH', ng: 'TH', oo: 'U', ou: 'aa U', ow: 'O U', oy: 'O I', ee: 'I', ea: 'I', ie: 'I', ai: 'E I', ay: 'E I', ei: 'E I', ey: 'E I', au: 'O', aw: 'O', oa: 'O', er: 'RR', ir: 'RR', ur: 'RR', wh: 'U', qu: 'U', gh: '' };
  const ONE = { a: 'aa', e: 'E', i: 'I', o: 'O', u: 'aa', y: 'I', p: 'PP', b: 'PP', m: 'PP', f: 'FF', v: 'FF', t: 'TH', d: 'TH', l: 'TH', n: 'TH', k: 'TH', g: 'TH', c: 'TH', x: 'SS', s: 'SS', z: 'SS', j: 'SS', r: 'RR', w: 'U', h: '' };
  const VOWEL = { aa: .9, E: .6, I: .45, O: .8, U: .4 };
  const speech = text => {  // [[shape, start]], word starts, length in ms
    const units = [], words = []; let t = 0; const push = (v, d) => { units.push([v, t]); t += d; };
    for (const token of text.replace(/[’']/g, '').split(/\s+/)) {
      words.push(t); let w = token.toLowerCase().replace(/[^a-z0-9]/g, ''); if (w.length > 2 && w.endsWith('e') && !w.endsWith('ee')) w = w.slice(0, -1);
      for (let i = 0; i < w.length;) { const two = DI[w.slice(i, i + 2)], got = two === undefined ? ONE[w[i]] ?? 'E' : two; i += two === undefined ? 1 : 2; for (const v of got.split(' ')) if (v) push(v, VOWEL[v] ? 96 : 58); }
      if (/[.!?…]$/.test(token)) push('sil', 300); else if (/[,;:]$/.test(token)) push('sil', 170); else push('sil', 26);
    }
    return { units, words, ms: t };
  };

  /* ---------- one partner on one canvas ---------- */
  const pointer = { x: 0, y: 0, at: -1e9 }, noise = (t, s) => Math.sin(t * .37 + s) * .5 + Math.sin(t * .83 + s * 2.1) * .32 + Math.sin(t * 1.71 + s * 3.7) * .18;
  class Actor {
    constructor(el, i) {
      this.el = el; this.art = ART[el.dataset.actor]; this.who = el.dataset.actor; this.canvas = $('canvas', el); this.ctx = null; this.seed = i * 7.3 + 1; this.near = this.seen = false; this.shown = true;
      this.mood = 'idle'; this.pose = 'rest'; this.body = 'rest'; this.from = ''; this.steps = []; this.stepAt = 0; this.fadeAt = -1e4; this.talk = null; this.blinkAt = 1500 + i * 700; this.key = '';
      this.m = { yaw: 0, pitch: 0, roll: 0, gx: 0, gy: 0, brow: 0, hair: 0, turn: 0, lean: 0, breath: 0, dip: 0, zoom: 0 }; this.v = { yaw: 0, pitch: 0, roll: 0, hair: 0 }; this.nod = 0;
    }
    load() { if (this.near) return; this.near = true; Promise.all([this.pic('rest').job, picture(`${this.who}-face`).job]).then(() => { this.sheet = document.createElement('canvas'); this.sheet.width = this.art.w; this.sheet.height = this.art.h; this.s = this.sheet.getContext('2d'); this.key = ''; if (moving()) wake(); else this.still(); }); }
    pic(b) { return picture(`${this.who}-${b}`); }
    ready() { return this.sheet && this.pic('rest').ok && picture(`${this.who}-face`).ok; }
    gesture(g) {  // rest -> halfway -> pose, one step at a time, as in the app
      if (g === this.pose) return; const out = this.pose === 'rest' ? [] : [`m-${this.pose}`], into = g === 'rest' ? ['rest'] : [`m-${g}`, `g-${g}`]; this.pose = g; this.steps = [...out, ...into]; this.steps.forEach(s => this.pic(s)); this.stepAt = 0; wake();
    }
    say(text, mood = 'talk', gesture = 'explain') { const s = speech(text); this.talk = { ...s, t0: performance.now(), next: 0 }; this.after = mood; this.mood = 'talk'; this.gesture(gesture); this.restAt = performance.now() + s.ms + 1500; wake(); if (!moving()) { this.mood = mood; this.still(); } return s; }
    feel(mood, gesture) { this.talk = null; this.mood = mood; this.gesture(gesture); this.restAt = performance.now() + 2600; wake(); if (!moving()) this.still(); }
    compose(body, from, mix, eye, mouth) {
      const key = `${body}|${from}|${mix}|${eye}|${mouth}`; if (key === this.key) return; this.key = key;
      const { s, art } = this, face = picture(`${this.who}-face`).im, rows = Math.ceil(EYES.length / 4); s.globalAlpha = 1; s.globalCompositeOperation = 'copy'; s.drawImage(this.pic(from && mix < 1 ? from : body).im, 0, 0); s.globalCompositeOperation = 'source-over';
      if (from && mix < 1) { s.globalAlpha = mix; s.drawImage(this.pic(body).im, 0, 0); s.globalAlpha = 1; }
      const [ex, ey, ew, eh] = art.eyes, [mx, my, mw, mh] = art.mouth, e = EYES.indexOf(eye), o = MOUTHS.indexOf(mouth);
      s.drawImage(face, e % 4 * ew, Math.floor(e / 4) * eh, ew, eh, ex, ey, ew, eh); s.drawImage(face, o % 4 * mw, rows * eh + Math.floor(o / 4) * mh, mw, mh, mx, my, mw, mh);
      if (gl3 && !gl3.lost) this.tex = gl3.texture(this.sheet, this.tex);
    }
    paint() {
      if (!this.width) this.measure(); const w = this.width, h = this.height; if (!w) return;
      if (!this.ctx) this.ctx = this.canvas.getContext('2d'); if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
      this.ctx.globalCompositeOperation = 'copy';
      if (gl3 && !gl3.lost && this.tex) { const c = gl3.draw(this.tex, this.art, this.m, w, h); this.ctx.drawImage(c, 0, c.height - h, w, h, 0, 0, w, h); } else this.ctx.drawImage(this.sheet, 0, 0, w, h);
      if (!this.live) { this.live = true; this.el.classList.add('live'); }
    }
    measure() { const w = this.el.offsetWidth, d = Math.min(2, devicePixelRatio || 1); this.width = Math.min(1080, Math.round(w * d)); this.height = Math.round(this.width * this.art.h / this.art.w); }
    still() {  // no motion: the finished pose
      if (!this.ready()) return; const g = this.pose === 'rest' ? 'rest' : `g-${this.pose}`, p = this.pic(g); if (!p.ok) { p.job.then(() => { if (p.ok && !moving()) this.still(); }); return; }
      const [mouth, eye] = FACE[this.mood]; Object.keys(this.m).forEach(k => { this.m[k] = 0; }); this.compose(g, '', 1, eye, mouth === 'sil' ? 'smile' : mouth); this.body = g; this.steps = []; this.paint();
    }
    step(now, dt) {
      if (!this.ready()) return; const t = now / 1000, m = this.m, v = this.v;
      if (this.steps.length && now >= this.stepAt) { const next = this.pic(this.steps[0]); if (next.ok) { this.from = this.body; this.body = this.steps.shift(); this.fadeAt = now; this.stepAt = now + 150; } }
      if (this.restAt && now > this.restAt && !this.talk) { this.restAt = 0; this.mood = 'idle'; this.gesture('rest'); }
      let [mouth, eye] = FACE[this.mood], open = 0;
      if (this.talk) {
        const T = this.talk, at = now - T.t0; while (T.next < T.units.length - 1 && T.units[T.next + 1][1] <= at) T.next++;
        if (at > T.ms) { this.talk = null; this.mood = this.after; [mouth, eye] = FACE[this.mood]; } else { mouth = T.units[T.next][0]; open = VOWEL[mouth] || 0; if (mouth === 'sil') mouth = 'smile'; if (this.after === 'happy' || this.after === 'cheer') eye = Math.sin(at / 900) > .2 ? 'smile' : 'open'; }
      }
      if (now > this.blinkAt) { const b = now - this.blinkAt; if (eye === 'open') eye = b < 45 || (b > 115 && b < 160) ? 'blinkHalf' : b < 115 ? 'blink' : eye; if (b > 170) this.blinkAt = now + 2400 + Math.abs(noise(t, this.seed)) * 4200; }
      const mix = Math.round(clamp((now - this.fadeAt) / 130) * 6) / 6; this.compose(this.body, this.from, mix, eye, mouth);
      // where to look: the mouse if it is moving, otherwise a slow wander
      let lx = noise(t, this.seed) * .5, ly = noise(t, this.seed + 9) * .3; const follow = clamp(1 - (now - pointer.at - 2600) / 900);
      if (follow > 0 && this.box) { const b = this.box; lx = lerp(lx, clamp((pointer.x - b.x) / 520, -1, 1), follow); ly = lerp(ly, clamp((b.y - pointer.y) / 420, -1, 1), follow); }
      const mo = { think: [-.1, .09, .07], happy: [0, 0, .045], cheer: [0, .05, -.03], surprised: [0, .09, 0], listen: [0, -.02, .05] }[this.mood] || [0, 0, 0]; this.nod = Math.max(this.nod - dt * 5, open);
      const spring = (k, to, K, Z) => { v[k] += (K * (to - m[k]) - 2 * Z * Math.sqrt(K) * v[k]) * dt; m[k] += v[k] * dt; };
      spring('yaw', lx * .2 + mo[0], 46, .75); spring('pitch', ly * .13 + mo[1] - this.nod * .05, 60, .7); spring('roll', noise(t * .8, this.seed + 4) * .028 + mo[2] * .6 + lx * .02, 30, .8); spring('hair', clamp(-v.yaw * .16, -.05, .05), 70, .38);
      m.gx += (clamp(lx * 1.1, -.8, .8) - m.gx) * Math.min(1, dt * 14); m.gy += (clamp(ly * .8, -.5, .5) - m.gy) * Math.min(1, dt * 14); m.brow += ((this.mood === 'surprised' ? .8 : this.mood === 'listen' ? .3 : open * .35) - m.brow) * Math.min(1, dt * 7);
      m.breath = (1 - Math.cos((t / 3.9 + this.seed) * 6.283)) * .5; m.lean = noise(t * .6, this.seed + 2) * .012; m.turn = m.yaw * .05; m.dip = this.mood === 'cheer' ? Math.max(0, Math.sin(t * 7)) * .008 : 0; m.zoom += ((this.mood === 'listen' ? .8 : 0) - m.zoom) * Math.min(1, dt * 3);
      this.paint();
    }
  }
  const actors = $$('[data-actor]').map((el, i) => new Actor(el, i)), by = Object.fromEntries(actors.map(a => [a.el.dataset.name, a]));
  const nearby = new IntersectionObserver(l => l.forEach(e => { const a = actors.find(x => x.el === e.target); if (e.isIntersecting) a.load(); }), { rootMargin: '700px' });
  const inView = new IntersectionObserver(l => { l.forEach(e => { const a = actors.find(x => x.el === e.target); a.seen = e.isIntersecting; const r = e.boundingClientRect; a.box = { x: r.left + r.width / 2, y: r.top + r.height * .36 }; }); wake(); }, { threshold: [0, .3, .7] });
  actors.forEach(a => { nearby.observe(a.el); inView.observe(a.el); });
  addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; pointer.x = e.clientX; pointer.y = e.clientY; pointer.at = performance.now(); }, { passive: true });

  /* ---------- a line: words appear as the partner says them ---------- */
  const write = (el, text, ja, s) => {
    const p = $('[lang=en]', el), small = $('small', el); p.textContent = '';
    if (moving() && s) { text.split(/\s+/).forEach((w, i) => { if (i) p.append(' '); const span = document.createElement('span'); span.className = 'w'; span.textContent = w; span.style.setProperty('--d', `${Math.round(s.words[i] || 0)}ms`); p.append(span); }); el.style.setProperty('--end', `${Math.round(s.ms * .7)}ms`); el.classList.remove('talking'); void el.offsetWidth; el.classList.add('talking'); } else { p.textContent = text; el.classList.remove('talking'); }
    if (small && ja !== undefined) small.textContent = ja;
  };
  const line = (name, el, text, ja, mood, gesture) => write(el, text, ja, by[name].say(text, mood, gesture));

  /* ---------- reveal and sleeping loops ---------- */
  const seen = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .06 });
  $$('[data-rise]').forEach(el => seen.observe(el));
  const flow = $('[data-flow]'); new IntersectionObserver(([e]) => flow.classList.toggle('asleep', !e.isIntersecting)).observe(flow);

  /* ---------- hello ---------- */
  const heroSay = $('[data-hero-say]'), HELLO = [['Hi! I’m so glad you’re here.', 'こんにちは！来てくれてうれしいです。', 'happy', 'thumbs'], ['Nice to meet you, too! Shall we start?', 'こちらこそ、はじめまして！始めましょうか？', 'happy', 'offer'], ['Hello! Take your time. One word is enough.', 'こんにちは！ゆっくりで大丈夫。ひとことで十分です。', 'happy', 'heart']];
  $('[data-hero-reply]').hidden = false;
  let answered = 0;
  $$('[data-hello]').forEach(b => b.addEventListener('click', () => {
    $$('[data-hello]').forEach(x => x.setAttribute('aria-pressed', String(x === b))); const [en, ja, mood, g] = HELLO[+b.dataset.hello], turn = ++answered;
    if (!moving()) { line('hero', heroSay, en, ja, mood, g); tried('hello'); return; }
    by.hero.feel('listen', 'listen'); setTimeout(() => { if (turn === answered) line('hero', heroSay, en, ja, mood, g); }, 520); tried('hello');
  }));

  /* ---------- places: the next place opens out of a speech bubble ---------- */
  const placesBox = $('[data-places]'), pin = $('.bt-pin'), places = $$('[data-place]'), stops = $$('.bt-stops li'), placesHead = $('.bt-places-head');
  const rims = places.map((p, i) => { p.style.setProperty('--n', i * 2 + 1); p.classList.toggle('near', !i); if (!i) return null; const r = document.createElement('div'); r.setAttribute('aria-hidden', 'true'); r.style.cssText = `position:absolute;inset:0;background:${i % 2 ? '#ff7a59' : '#0aa5b4'};z-index:${i * 2 + 1};visibility:hidden`; p.before(r); return r; });
  const placeLine = places.slice(0, 4).map((p, i) => ({ el: $('.bt-say', p), text: $('.bt-say p', p).textContent, g: ['offer', 'explain', 'offer', 'point'][i] }));
  let stopAt = -1, stepNow = '';
  const bubble = (q, w, h, side, grow) => {  // a speech bubble as a path, from a small one at your reply to one that covers the stage
    const e = smooth(q), bw = lerp(30, w * 1.5, Math.pow(e, 1.35)) + grow * 2, bh = lerp(22, h * 1.6, Math.pow(e, 1.5)) + grow * 2, cx = lerp(side ? w * .72 : w * .3, w / 2, e), cy = lerp(h * .55, h / 2, e), x = cx - bw / 2, y = cy - bh / 2, r = Math.min(bw, bh) * .34, tail = Math.min(bw, bh) * .24, k = v => v.toFixed(1);
    const X = x + bw, Y = y + bh, base = `M${k(x + r)} ${k(y)}H${k(X - r)}Q${k(X)} ${k(y)} ${k(X)} ${k(y + r)}`;
    return side ? `${base}V${k(Y - r)}Q${k(X)} ${k(Y)} ${k(X + tail * .5)} ${k(Y + tail)}Q${k(X - tail)} ${k(Y + tail * .5)} ${k(X - r)} ${k(Y)}H${k(x + r)}Q${k(x)} ${k(Y)} ${k(x)} ${k(Y - r)}V${k(y + r)}Q${k(x)} ${k(y)} ${k(x + r)} ${k(y)}Z`
      : `${base}V${k(Y - r)}Q${k(X)} ${k(Y)} ${k(X - r)} ${k(Y)}H${k(x + r)}Q${k(x + tail)} ${k(Y + tail * .5)} ${k(x - tail * .5)} ${k(Y + tail)}Q${k(x)} ${k(Y)} ${k(x)} ${k(Y - r)}V${k(y + r)}Q${k(x)} ${k(y)} ${k(x + r)} ${k(y)}Z`;
  };
  const showPlaces = p => {
    const u = p * 5, w = vw, h = vh - head; let top = 0;
    places.forEach((el, i) => {
      if (u > i - 1.15) el.classList.add('near');  // the next place is fetched one scene ahead
      const q = i ? clamp((u - i + .06) / .36) : 1, gone = i < 4 && u > i + 1.3, on = q > 0 && !gone; el.classList.toggle('on', on); const a = by[`place${i}`]; if (a) a.shown = on; if (on) top = i;
      if (i) { const open = q >= 1; rims[i].style.visibility = on && !open ? 'visible' : 'hidden'; if (on && !open) { rims[i].style.clipPath = `path("${bubble(q, w, h, i % 2, 7 + 9 * q)}")`; el.style.clipPath = `path("${bubble(q, w, h, i % 2, 0)}")`; } else el.style.clipPath = ''; }
      const marks = i ? i === 4 ? [.18, 9, 9] : [.24, .48, .64] : [.03, .3, .5], had = el.classList.contains('s1'); marks.forEach((m, k) => el.classList.toggle(`s${k + 1}`, on && u >= i + m));
      if (i < 4 && on && !had && el.classList.contains('s1')) { const l = placeLine[i]; line(`place${i}`, l.el, l.text, undefined, 'listen', l.g); }
      if (i < 4 && on) { const st = u >= i + marks[2] ? 2 : u >= i + marks[1] ? 1 : 0; if (st && stepNow !== `${i}${st}`) { stepNow = `${i}${st}`; a.feel(st === 1 ? 'listen' : 'happy', st === 1 ? 'listen' : 'thumbs'); } }
      if (on) el.firstElementChild.style.transform = `scale(${(1.1 - .07 * clamp(u - i)).toFixed(4)})`;
    });
    placesHead.classList.toggle('gone', u > .84); const at = Math.min(4, u - top > .15 || !top ? top : top - 1); if (at !== stopAt) { stopAt = at; stops.forEach((s, i) => s.classList.toggle('on', i === at)); }
  };

  /* ---------- answer it yourself ---------- */
  const TURNS = [
    [{ t: 'Yes, I do. I live on the second floor.', r: 'Oh, great! I’m Emily. What’s your name?', ja: 'わあ、よかった！エミリーです。お名前は？', word: 'What’s your name?：お名前は？', m: 'happy', g: 'heart' },
      { t: 'Yes, I live in here since 2020.', fix: ['Yes, I’ve lived here since 2020.', '2020年から今も続いているので have lived にします。here の前に in は要りません。'], r: 'Since 2020? You must know this area well! I’m Emily. What’s your name?', ja: '2020年から？この辺りにくわしいんですね！エミリーです。お名前は？', word: 'must：きっと〜でしょう<br>area：地域、辺り', m: 'surprised', g: 'offer' },
      { t: 'Yes.', fix: ['Yes.', 'ひとことで伝わっています。Yes, I do. と答えることもできます。'], r: 'Oh, good! Nice to meet you. I’m Emily. And you are?', ja: 'よかった！はじめまして。エミリーです。あなたは？', word: 'And you are?：（名前をたずねて）あなたは？', m: 'happy', g: 'thumbs' }],
    [{ t: 'I’m Ken. Welcome to the building!', r: 'Thank you, Ken! That’s so kind. Do you know a good place for coffee?', ja: 'ありがとう、ケン！ご親切に。コーヒーのおいしいお店を知っていますか？', word: 'kind：親切な<br>place：場所、店', m: 'happy', g: 'heart' },
      { t: 'I am call Ken.', fix: ['I’m called Ken.', '「ケンと呼ばれています」は called にします。Call me Ken. も自然です。'], r: 'Nice to meet you, Ken! Do you know a good place for coffee?', ja: 'はじめまして、ケン！コーヒーのおいしいお店を知っていますか？', word: 'place：場所、店', m: 'happy', g: 'offer' },
      { t: 'My name is Ken. Are you new in town?', r: 'Yes, I am! Everything is new to me. Do you know a good place for coffee?', ja: 'そうなんです！何もかも初めてで。コーヒーのおいしいお店を知っていますか？', word: 'new to me：私には初めての', m: 'talk', g: 'explain' }],
    [{ t: 'There’s a nice café near the station. Shall we go together?', r: 'I’d love to! How about Saturday morning?', ja: 'ぜひ！土曜の朝はどうですか？', word: 'I’d love to!：ぜひ！<br>How about …?：〜はどうですか？', m: 'cheer', g: 'cheer', last: 'Sounds good. See you on Saturday!' },
      { t: 'It has a café near the station.', fix: ['There’s a café near the station.', '「〜があります」と場所を伝えるときは There’s で始めます。'], r: 'Near the station? I’ll try it tomorrow. Thank you, Ken!', ja: '駅の近く？明日行ってみます。ありがとう、ケン！', word: 'try：試す、行ってみる', m: 'happy', g: 'thumbs', last: 'You’re welcome! Enjoy your coffee.' },
      { t: 'Sorry, I don’t know. I usually drink tea.', r: 'That’s OK! Maybe we can find one together.', ja: '大丈夫！いっしょに探せるかもしれませんね。', word: 'maybe：もしかすると<br>together：いっしょに', m: 'happy', g: 'offer', last: 'That sounds fun!' }],
  ];
  const HINTS = ['Yes, I do. I live on the second floor.', 'I’m Ken. Welcome to the building!', 'There’s a nice café near the station. Shall we go together?'];
  const play = $('[data-play]'), log = $('[data-log]'), choices = $('[data-choices]'), dock = Object.fromEntries($$('[data-dock] [data-help]').map(e => [e.dataset.help, e])), goals = $$('.bt-goals li'), dockStart = Object.fromEntries(Object.entries(dock).map(([k, e]) => [k, $('p', e).innerHTML])); let game = 0, turn = 0;
  const help = (k, htmlText) => { const p = $('p', dock[k]); p.innerHTML = htmlText; dock[k].classList.remove('new'); void dock[k].offsetWidth; dock[k].classList.add('new'); };
  const add = (kind, text) => { const d = document.createElement('div'); d.className = `bt-${kind} pop`; if (kind === 'say') { const b = document.createElement('b'); b.textContent = 'Emily'; d.append(b); } const p = document.createElement('p'); p.lang = 'en'; p.textContent = text; d.append(p); log.append(d); log.scrollTop = log.scrollHeight; return d; };
  const ask = () => {
    choices.replaceChildren();
    if (turn >= TURNS.length) {
      const d = document.createElement('div'); d.className = 'bt-done pop'; const p = document.createElement('p'); p.textContent = '3つの目標を達成しました！'; const b = document.createElement('button'); b.type = 'button'; b.className = 'again'; b.textContent = '別の返事で、もう一度'; b.addEventListener('click', restart); d.append(p, b); choices.append(d); return;
    }
    const p = document.createElement('p'); p.textContent = '返事をえらぶ'; choices.append(p);
    TURNS[turn].forEach(c => { const b = document.createElement('button'); b.type = 'button'; b.lang = 'en'; b.textContent = c.t; b.className = 'pop'; b.addEventListener('click', () => reply(c)); choices.append(b); });
  };
  const reply = c => {
    const mine = game, n = turn++; tried('reply'); add('you', c.t); choices.replaceChildren(); by.play.feel('listen', 'listen'); goals[n].classList.add('ok'); $('[data-goal-n]').textContent = n + 1;
    help('fix', c.fix ? `<span lang="en">${c.fix[0]}</span><small>${c.fix[1]}</small>` : 'Perfect! 完璧です！');
    const answer = () => { if (mine !== game) return; const d = add('say', ''), s = by.play.say(c.r, c.m, c.g); write(d, c.r, undefined, s); log.scrollTop = log.scrollHeight; help('tr', c.ja); help('word', c.word); help('hint', HINTS[turn] || c.last); setTimeout(() => { if (mine === game) ask(); }, moving() ? Math.min(1500, s.ms * .5) : 0); };
    if (moving()) { setTimeout(() => { if (mine === game) by.play.feel('think', 'think'); }, 420); setTimeout(answer, 1150); } else answer();
  };
  const restart = () => { game++; turn = 0; log.replaceChildren(log.firstElementChild); goals.forEach(g => g.classList.remove('ok')); $('[data-goal-n]').textContent = 0; Object.entries(dockStart).forEach(([k, v]) => { $('p', dock[k]).innerHTML = v; }); line('play', log.firstElementChild, $('[lang=en]', log.firstElementChild).textContent, undefined, 'happy', 'wave'); ask(); choices.querySelector('button').focus({ preventScroll: true }); };
  ask();

  /* ---------- 1,500 scenes in one bubble ---------- */
  const many = $('[data-many]'), cloudBox = $('[data-cloud-box]'), cloud = $('[data-cloud]'), level = $('#bt-level'), pickBox = $('.bt-pick'), NAMES = ['はじめのひとこと', '短い受け答え', '身近な雑談', '日常の質問とお願い', '簡単な誘いと相談', '情報を聞いて伝える', '希望と予定を話し合う', '違いを説明・調整する', '問題を相談して解決する', '条件を整理して合意する'];
  const INK = ['#ffc23d', '#ffb046', '#ff9b4f', '#ff8658', '#ff7a6e', '#e88fb0', '#9fb4ff', '#6fc6f0', '#35c5d3', '#4fe0c0'];
  let data = null, dots = null, gather = 0, drawnAt = -1, weights = NAMES.map((_, i) => +(i === 0)), picked = -1, hover = -1, cw = 0, sprites = null, bag = [];
  const inBubble = (x, y) => { const L = 2, T = 2, R = 98, B = 76, r = 26, dx = Math.max(L + r - x, 0, x - (R - r)), dy = Math.max(T + r - y, 0, y - (B - r)); if (x >= L && x <= R && y >= T && y <= B && dx * dx + dy * dy <= r * r) return true; return y > 60 && y < 91 && x > 10 + (91 - y) * .02 && x < 44 - (y - 60) * 1.05 + 1; };
  const layout = () => {  // a hexagonal grid with exactly 1,500 points inside the bubble, level 1 in the middle
    let best = null;
    for (let s = 2.6; s > 1.9 && !best; s -= .0015) for (const o of [0, .35, .7]) { const pts = []; for (let r = 0, y = 2 + o; y < 92; y += s * .866, r++) for (let x = 2 + o + (r % 2) * s / 2; x < 98; x += s) if (inBubble(x, y)) pts.push([x, y]); if (pts.length === 1500) { best = { pts, s }; break; } }
    if (!best) return null; best.pts.sort((a, b) => Math.hypot(a[0] - 50, (a[1] - 39) * 1.25) - Math.hypot(b[0] - 50, (b[1] - 39) * 1.25));
    best.pts.forEach((p, i) => { const a = (i * 2.399963) % 6.283, f = 60 + (i * 37) % 70; p.push(50 + Math.cos(a) * f, 42 + Math.sin(a) * f, (i * 61) % 100 / 100); }); return best;
  };
  const drawCloud = () => {
    if (!dots || !cw) return; const c = cloud.getContext('2d'), k = cloud.width / 100; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cloud.width, cloud.height);
    for (let i = 0; i < 1500; i++) { const [x, y, sx, sy, d] = dots.pts[i], q = clamp((gather - d * .45) / .55), e = 1 - Math.pow(1 - q, 3); if (!q) continue; const l = data ? data.scenes[i][0] - 1 : i < 500 ? Math.floor(i / 100) : 5 + Math.floor((i - 500) / 200), w = weights[l], z = dots.s * k * (.86 + w * .3); c.globalAlpha = Math.min(1, q * 2) * (.55 + .45 * w); c.drawImage(sprites[l], lerp(sx, x, e) * k - z / 2, lerp(sy, y, e) * k - z / 2, z, z); }
    c.globalAlpha = 1; for (const i of [hover, picked]) if (i >= 0 && gather >= 1) { const [x, y] = dots.pts[i], z = dots.s * k * (i === picked ? 3 : 2.4); c.drawImage(sprites[10], x * k - z / 2, y * k - z * .62, z, z); }
  };
  const makeSprites = () => { sprites = [...INK, '#ffffff'].map((ink, i) => { const s = document.createElement('canvas'); s.width = s.height = 64; const c = s.getContext('2d'); c.fillStyle = ink; if (i === 10) { c.shadowColor = '#0008'; c.shadowBlur = 8; } c.beginPath(); c.roundRect(7, 8, 50, 42, i === 10 ? 17 : 19); c.fill(); c.beginPath(); c.moveTo(12, 38); c.lineTo(8, 60); c.lineTo(32, 49); c.fill(); return s; }); };
  const sizeCloud = () => { const w = cloud.clientWidth; if (!w) return; cw = w; const d = Math.min(2, devicePixelRatio || 1); cloud.width = Math.round(w * d); cloud.height = Math.round(cloud.width * .92); drawnAt = -1; drawCloud(); };
  let tweening = false;
  const tween = () => { tweening = true; wake(); };
  const levelText = () => { const n = +level.value; $('[data-level-n]').textContent = `レベル${n}`; $('[data-level-t]').textContent = NAMES[n - 1]; $('[data-level-c]').textContent = n < 6 ? '100場面・無料' : '200場面・Pro'; level.setAttribute('aria-valuetext', `レベル${n} ${NAMES[n - 1]}`); };
  const show = i => {
    if (!data) return; const [lv, place, title, who, en, ja, back, backJa] = data.scenes[i], people = who.map(n => data.names[n]); picked = i; if (+level.value !== lv) { level.value = lv; levelText(); }
    const f = people.find(p => p[1] === 'f'), m = people.find(p => p[1] === 'm'), duo = people.length === 2, lead = people[0][1] === 'f' ? 'pick1' : 'pick2';
    $('[data-pick-t]').textContent = title; $('[data-pick-names]').replaceChildren(...people.map(p => { const e = document.createElement('i'); e.textContent = p[0]; return e; }));
    const stage = $('.bt-stage', pickBox); stage.classList.toggle('duo', duo); by.pick1.el.classList.toggle('off', !f); by.pick2.el.classList.toggle('off', !m); by.pick1.shown = !!f; by.pick2.shown = !!m;
    const bg = $('[data-pick-bg]'), src = `${DIR}place-${data.places[place]}-s.webp`; if (!bg.src.endsWith(src)) { const im = new Image(); im.src = src; im.decode().then(() => { if (picked === i) { bg.src = src; if (moving()) bg.animate([{ opacity: .2, transform: 'scale(1.08)' }, { opacity: 1, transform: 'none' }], { duration: 480, easing: 'cubic-bezier(.23,1,.32,1)' }); } }).catch(() => { /* keep the last place */ }); }
    const say = $('[data-pick-say]'), you = $('[data-pick-you]');
    if (en) { line(lead, say, en, ja, 'happy', ['offer', 'explain', 'wave', 'heart'][i % 4]); if (duo) by[lead === 'pick1' ? 'pick2' : 'pick1'].feel('listen', 'listen'); you.hidden = false; $('p', you).textContent = back; $('small', you).textContent = `返事の例：${backJa}`; you.classList.remove('pop'); void you.offsetWidth; you.classList.add('pop'); }
    else { you.hidden = true; say.classList.remove('talking'); $('p', say).textContent = 'This one is in Pro.'; $('small', say).textContent = 'レベル6〜10は、BuddyTalk Proの場面です。'; by[lead].say('This one is in Pro.', 'listen', 'explain'); }
    tween();
  };
  const drawOne = () => { if (!data) return; const lv = +level.value; bag = bag.filter(i => data.scenes[i][0] === lv && i !== picked); if (!bag.length) { data.scenes.forEach((s, i) => { if (s[0] === lv && i !== picked) bag.push(i); }); for (let i = bag.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; } } show(bag.pop()); tried('scene'); };
  const openMany = new IntersectionObserver(([e], o) => { if (!e.isIntersecting) return; o.disconnect(); makeSprites(); dots = layout(); sizeCloud(); if (!moving()) gather = 1; drawCloud(); fetch(`${DIR}scenes.json`).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => { data = d; $('[data-draw]').hidden = false; drawCloud(); }).catch(() => { /* the example card stays */ }); }, { rootMargin: '900px' }); openMany.observe(many);
  let levelSoon = 0; level.addEventListener('input', () => { levelText(); tween(); clearTimeout(levelSoon); levelSoon = setTimeout(drawOne, 260); }); $('[data-draw]').addEventListener('click', drawOne); levelText();
  const dotAt = e => { if (!dots) return -1; const b = cloud.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 100, y = (e.clientY - b.top) / b.width * 100; let best = -1, d = 9; dots.pts.forEach((p, i) => { const q = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (q < d) { d = q; best = i; } }); return best; };
  cloud.addEventListener('click', e => { const i = dotAt(e); if (i >= 0 && data) { show(i); tried('scene'); } }); cloud.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const i = dotAt(e); if (i !== hover) { hover = i; drawnAt = -1; if (moving()) wake(); else drawCloud(); } }, { passive: true }); cloud.addEventListener('pointerleave', () => { hover = -1; drawnAt = -1; if (moving()) wake(); else drawCloud(); });

  /* ---------- story ---------- */
  const lines = $$('[data-lines] li'), storyNav = $('[data-story-nav]'), playBtn = $('.main', storyNav), caption = $('.bt-caption'); let at = 0, reading = false, storyTimer = 0, storySeen = false; storyNav.hidden = false;
  const texts = lines.map(l => $('p', l).textContent);
  const read = (i, talk = true) => {
    clearTimeout(storyTimer); at = (i + lines.length) % lines.length; lines.forEach((l, k) => l.classList.toggle('on', k === at)); $('[data-line-n]').textContent = `${at + 1} / ${lines.length}`; const who = lines[at].dataset.who === 'f' ? 'emma' : 'mike', other = who === 'emma' ? 'mike' : 'emma'; by[who].el.classList.remove('quiet'); by[other].el.classList.add('quiet');
    if (!talk) return; line(who, lines[at], texts[at], undefined, ['idle', 'happy', 'think', 'happy', 'cheer', 'happy'][at], ['think', 'point', 'explain', 'offer', 'cheer', 'wave'][at]); by[other].feel('listen', 'listen'); if (reading) storyTimer = setTimeout(() => { if (at + 1 < lines.length) read(at + 1); else setReading(false); }, speech(texts[at]).ms + 1900);
  };
  const setReading = on => { reading = on; playBtn.classList.toggle('playing', on); playBtn.setAttribute('aria-label', on ? '一時停止' : '再生'); if (!on) clearTimeout(storyTimer); };
  storyNav.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; tried('story'); if (b.dataset.ja !== undefined) { const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', String(on)); caption.classList.toggle('nojp', !on); return; } const d = +b.dataset.s; if (d) { setReading(false); read(at + d); return; } setReading(!reading); if (reading) read(at === lines.length - 1 ? 0 : at); });
  read(0, false); new IntersectionObserver(([e]) => { if (e.isIntersecting && !storySeen && moving()) { storySeen = true; setReading(true); read(0); } else if (!e.isIntersecting && reading) setReading(false); }, { threshold: .5 }).observe($('.bt-theatre'));

  /* ---------- screens, cloud switch, goodbye ---------- */
  const zoom = $('[data-zoom]'); $$('[data-shot]').forEach(b => b.addEventListener('click', () => { const s = $('img', b), big = $('img', zoom); big.src = s.src; big.alt = s.alt; zoom.showModal(); tried('screen'); })); zoom.addEventListener('click', e => { if (e.target.tagName !== 'IMG') zoom.close(); });
  const modes = $$('[data-for]'), setMode = m => { $$('[data-mode]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === m))); modes.forEach(d => d.classList.toggle('on', d.dataset.for === m)); flow.classList.toggle('offline', m === 'offline'); };
  $('[data-mode-switch]').hidden = false; $$('[data-mode]').forEach(b => b.addEventListener('click', () => { setMode(b.dataset.mode); tried('offline'); })); setMode('cloud');
  const end = $('[data-end]'); new IntersectionObserver(([e], o) => { if (e.isIntersecting) { o.disconnect(); line('end1', $('[data-end-say]'), 'See you in the next scene!', undefined, 'happy', 'wave'); by.end2.feel('happy', 'wave'); by.end1.restAt = by.end2.restAt = 0; } }, { threshold: .45 }).observe($('.bt-end-pair'));
  new IntersectionObserver(([e], o) => { if (e.isIntersecting && moving()) { o.disconnect(); if (!turn) line('play', log.firstElementChild, $('[lang=en]', log.firstElementChild).textContent, undefined, 'happy', 'wave'); } }, { threshold: .6 }).observe($('.bt-room .bt-stage'));

  /* ---------- the loop ---------- */
  const hero = $('[data-hero]'), story = $('[data-story]'), bar = $('[data-bar]'), depth = [[$('.bt-back', hero), .12], [by.hero.el, .05]], box = new Map(); let vh = innerHeight, vw = innerWidth, head = 76, raf = 0, last = 0, pos = scrollY, slow = 0, skip = false;
  const measure = () => { vh = innerHeight; vw = root.clientWidth; head = parseFloat(getComputedStyle(root).getPropertyValue('--tf-site-header-height')) || 76; [hero, placesBox, many, cloudBox, story, end].forEach(el => { const r = el.getBoundingClientRect(); box.set(el, [r.top + scrollY, r.height]); }); actors.forEach(a => a.measure()); const wire = $('.wire', flow); flow.style.setProperty('--run', `${Math.max(20, wire.clientWidth - 32)}px`); };
  const scenes = y => {
    const [ht, hh] = box.get(hero); if (y < ht + hh) depth.forEach(([el, k]) => { el.style.transform = `translate3d(0,${((y - ht + head) * k).toFixed(1)}px,0)`; });
    const [pt, ph] = box.get(placesBox); if (y > pt - vh && y < pt + ph) showPlaces(clamp((y + head - pt) / Math.max(1, ph - (vh - head)))); else if (y <= pt - vh) placesHead.classList.remove('gone');
    const [ct, ch] = box.get(cloudBox), g = Math.round(clamp((y + vh * .92 - ct) / (Math.min(ch, vh) * .95)) * 200) / 200; if (g !== gather && y > ct - vh * 1.2 && y < ct + ch) { gather = g; drawnAt = -1; }
  };
  const frame = now => {
    raf = 0; const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; const gap = scrollY - pos; pos = Math.abs(gap) < .6 ? scrollY : pos + gap * Math.min(1, dt * 13); scenes(pos); let busy = pos !== scrollY;
    if (tweening) { let left = 0; weights = weights.map((w, i) => { const to = +(i === +level.value - 1), n = w + (to - w) * Math.min(1, dt * 9); left += Math.abs(to - n); return Math.abs(to - n) < .01 ? to : n; }); tweening = left > .02; drawnAt = -1; busy = true; }
    if (drawnAt < 0 && dots) { drawCloud(); drawnAt = 1; }
    const live = actors.filter(a => a.seen && a.shown && a.near); slow = slow * .95 + (dt > .024 ? .05 : 0); skip = slow > .4 && !skip; if (!skip) live.forEach(a => a.step(now, slow > .4 ? dt * 2 : dt));
    if ((busy || live.length) && moving() && !document.hidden) raf = requestAnimationFrame(frame);
  };
  function wake() { if (!raf && moving() && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); } else if (!moving() && tweening) { weights = weights.map((_, i) => +(i === +level.value - 1)); tweening = false; drawCloud(); } }
  const sticky = y => { const [, h] = box.get(hero), [st, sh] = box.get(story), storyEnd = st + sh + vh * .4, [pt] = box.get(placesBox), mid = y + vh * .7, pinned = mid > pt && mid < storyEnd; bar.classList.toggle('off', y < h * .75 || y + vh * .7 > box.get(end)[0] || pinned); };
  addEventListener('scroll', () => { sticky(scrollY); wake(); }, { passive: true }); document.addEventListener('visibilitychange', wake);
  const refresh = () => {
    measure(); pos = scrollY; sizeCloud();
    if (moving()) { scenes(pos); wake(); } else { cancelAnimationFrame(raf); raf = 0; gather = 1; weights = weights.map((_, i) => +(i === +level.value - 1)); drawCloud(); places.forEach((p, i) => { p.style.clipPath = ''; p.firstElementChild.style.transform = ''; if (rims[i]) rims[i].style.visibility = 'hidden'; }); depth.forEach(([el]) => { el.style.transform = ''; }); actors.forEach(a => { a.talk = null; a.shown = a.name !== ''; a.still(); }); }
    sticky(pos);
  };
  let soon = 0, lastW = innerWidth; addEventListener('resize', () => { if (innerWidth === lastW && Math.abs(innerHeight - vh) < 140) return; lastW = innerWidth; clearTimeout(soon); soon = setTimeout(refresh, 120); }, { passive: true }); addEventListener('load', refresh); new ResizeObserver(measure).observe(main);

  /* ---------- motion switch: shared with the home page ---------- */
  const toggle = $('[data-motion]'), label = () => { $('b', toggle).textContent = moving() ? '動きを止める' : '動かす'; }; toggle.hidden = false; bar.hidden = false; label();
  toggle.addEventListener('click', () => {
    const here = $$(':scope > section').filter(s => s.getBoundingClientRect().top <= vh * .4).pop(), on = root.classList.toggle('mo'); try { localStorage.setItem('tf-motion', on ? 'on' : 'off'); } catch { /* private mode */ }
    label(); setReading(false); $$('.talking').forEach(e => e.classList.remove('talking')); if (here) scrollTo({ top: here.getBoundingClientRect().top + scrollY - head, behavior: 'instant' }); refresh();
  });
  root.classList.add('ready'); refresh();
  if (moving()) line('hero', heroSay, $('[lang=en]', heroSay).textContent, undefined, 'happy', 'wave'); else by.hero.feel('happy', 'wave');
})();
