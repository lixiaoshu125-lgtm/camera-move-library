/* 示意动画：一个小的三维线框舞台，按条目的 rig 把虚拟摄影机动起来。不依赖任何库。
   舞台：主体胶囊站在原点（高 1.7，白点是脸，默认朝 +z），地面网格，背景柱子，近处一个小方块（看视差）。
   坐标：y 向上；摄影机默认在 +z 方向看向主体。右上角小图是俯视图：橙色线是机位走过的路，箭头是镜头朝向。

   预设（rig.preset）和参数（括号里是默认值）：
   static     固定            dist(5) height(1.5) yaw(0 绕主体的角度) roll(0) look_y(1.2)
   dolly      推 / 拉         from(7) to(3)  —— 机位到主体的距离
   zoom       变焦            fov_from(45) fov_to(16) dist(6)
   dollyzoom  滑动变焦        from(7) to(2.6) —— 主体大小不变，背景透视变
   pan        左右摇          from(-35) to(35) dist(6) —— 机身转的角度，0 = 正对主体
   tilt       上下摇          from(-12) to(30) dist(6)
   truck      横移            from(-3) to(3) dist(5)
   pedestal   垂直升降(平视)  from(0.4) to(2.8) dist(5)
   crane      摇臂升降(盯主体) from(0.5) to(5) dist(6) dist_to(同 dist)
   orbit      环绕            from(-60) to(60) dist(5) dist_to height(1.5) height_to
   roll       旋转            from(0) to(180) dist(5)
   handheld   手持            dist(4) shake(1)
   follow     跟拍            side("back" | "front" | "side") dist(3.5) —— 主体自动走起来
   whip       甩镜            from(-80) to(0) dist(6)
   topdown    俯拍            from(4) to(9) spin(0 转多少度)
   flythrough FPV / 穿越      from(14) to(1.5) wobble(1)
   drone      航拍拉远升起    from(4) to(14) height(1.6) height_to(9)
   turntable  产品转台        dist(4.5) —— 机位不动，主体自己转
   pov        第一人称        mode("walk" | "look")
   所有预设通用：fov(40) height subject("still"|"walk"|"run"|"spin"|"settle"|"car") shake(0–2) dur(4 秒) ease("inout"|"linear"|"in"|"out"|"snap")
               cut(0–1：到这个时刻换场景，转场式运镜用)
   关键帧写法：{"keys":[{"t":0,"pos":[x,y,z],"look":[x,y,z],"fov":40,"roll":0},…], "rel":true(坐标跟着主体走), 其余通用参数同上}
*/
(function () {
  const D = Math.PI / 180;
  const lerp = (a, b, t) => a + (b - a) * t;
  const EASE = {
    linear: t => t, inout: t => t * t * (3 - 2 * t), in: t => t * t, out: t => 1 - (1 - t) * (1 - t),
    snap: t => 1 - Math.pow(1 - t, 5),
  };
  const N = 24;
  const samp = f => Array.from({ length: N + 1 }, (_, i) => Object.assign({ t: i / N }, f(i / N)));

  function expand(r) {
    r = Object.assign({}, r);
    const p = r.preset, h = r.height ?? 1.5, ly = r.look_y ?? 1.2, fov = r.fov ?? 40;
    let keys = r.keys, o = {};
    const yawPos = (deg, d, y) => [Math.sin(deg * D) * d, y, Math.cos(deg * D) * d];
    if (keys) { /* 自带关键帧 */ }
    else if (p === 'dolly') { const a = r.from ?? 7, b = r.to ?? 3; keys = samp(t => ({ pos: [0, h, lerp(a, b, t)], look: [0, ly, 0] })); }
    else if (p === 'zoom') { const d = r.dist ?? 6; keys = samp(t => ({ pos: [0, h, d], look: [0, ly, 0], fov: lerp(r.fov_from ?? 45, r.fov_to ?? 16, t) })); }
    else if (p === 'dollyzoom') {
      const a = r.from ?? 7, b = r.to ?? 2.6, k = Math.tan(fov * D / 2) * a;
      keys = samp(t => { const d = lerp(a, b, t); return { pos: [0, h, d], look: [0, ly, 0], fov: 2 * Math.atan(k / d) / D }; });
    }
    else if (p === 'pan' || p === 'whip') {
      const d = r.dist ?? 6, a = r.from ?? (p === 'whip' ? -80 : -35), b = r.to ?? (p === 'whip' ? 0 : 35);
      keys = samp(t => { const g = lerp(a, b, t) * D; return { pos: [0, h, d], look: [Math.sin(g) * d, ly, d - Math.cos(g) * d] }; });
      if (p === 'whip') { o.ease = 'snap'; o.blur = 1; o.dur = 1.6; }
    }
    else if (p === 'tilt') {
      const d = r.dist ?? 6, a = r.from ?? -12, b = r.to ?? 30;
      keys = samp(t => { const g = lerp(a, b, t) * D; return { pos: [0, h, d], look: [0, h + Math.tan(g) * d, 0] }; });
    }
    else if (p === 'truck') { const d = r.dist ?? 5, a = r.from ?? -3, b = r.to ?? 3; keys = samp(t => { const x = lerp(a, b, t); return { pos: [x, h, d], look: [x, h, 0] }; }); }
    else if (p === 'pedestal') { const d = r.dist ?? 5, a = r.from ?? 0.4, b = r.to ?? 2.8; keys = samp(t => { const y = lerp(a, b, t); return { pos: [0, y, d], look: [0, y, 0] }; }); }
    else if (p === 'crane') { const d = r.dist ?? 6, d2 = r.dist_to ?? d, a = r.from ?? 0.5, b = r.to ?? 5; keys = samp(t => ({ pos: [0, lerp(a, b, t), lerp(d, d2, t)], look: [0, ly, 0] })); }
    else if (p === 'orbit') {
      const d = r.dist ?? 5, d2 = r.dist_to ?? d, a = r.from ?? -60, b = r.to ?? 60, h2 = r.height_to ?? h;
      keys = samp(t => ({ pos: yawPos(lerp(a, b, t), lerp(d, d2, t), lerp(h, h2, t)), look: [0, ly, 0] }));
    }
    else if (p === 'roll') { const d = r.dist ?? 5; keys = samp(t => ({ pos: [0, h, d], look: [0, ly, 0], roll: lerp(r.from ?? 0, r.to ?? 180, t) })); }
    else if (p === 'handheld') { const d = r.dist ?? 4; keys = [{ t: 0, pos: [0, h, d], look: [0, ly, 0] }, { t: 1, pos: [0.15, h, d - 0.2], look: [0, ly, 0] }]; o.shake = r.shake ?? 1; }
    else if (p === 'follow') {
      const d = r.dist ?? 3.5, s = r.side || 'back';
      const pos = s === 'front' ? [d, h, 0.3] : s === 'side' ? [0, h, d] : [-d, h, 0.3];
      keys = [{ t: 0, pos, look: [0, ly, 0] }, { t: 1, pos, look: [0, ly, 0] }];
      o.rel = true; o.subject = r.subject || 'walk'; o.shake = r.shake ?? 0.25; o.ease = 'linear';
    }
    else if (p === 'topdown') {
      const a = r.from ?? 4, b = r.to ?? 9, sp = r.spin ?? 0;
      keys = samp(t => ({ pos: [0, lerp(a, b, t), 0.01], look: [0, 0, 0], roll: lerp(0, sp, t) }));
    }
    else if (p === 'flythrough') {
      const a = r.from ?? 14, b = r.to ?? 1.5, w = r.wobble ?? 1;
      keys = samp(t => ({ pos: [Math.sin(t * 6) * 1.2 * w * (1 - t), lerp(3, 1.3, t) + Math.sin(t * 9) * 0.3 * w, lerp(a, b, t)], look: [0, 1.2, lerp(a, b, t) - 4], roll: Math.sin(t * 6 + 1) * 18 * w * (1 - t), fov: 70 }));
      o.ease = 'in';
    }
    else if (p === 'drone') {
      const a = r.from ?? 4, b = r.to ?? 14, h2 = r.height_to ?? 9, h1 = r.height ?? 1.6;
      keys = samp(t => ({ pos: [0, lerp(h1, h2, t), lerp(a, b, t)], look: [0, ly, 0] }));
    }
    else if (p === 'turntable') { const d = r.dist ?? 4.5; keys = [{ t: 0, pos: [0, h, d], look: [0, 1, 0] }, { t: 1, pos: [0, h, d], look: [0, 1, 0] }]; o.subject = 'spin'; }
    else if (p === 'pov') {
      if (r.mode === 'look') keys = samp(t => { const g = Math.sin(t * Math.PI * 2) * 55 * D; return { pos: [0, 1.6, 6], look: [Math.sin(g) * 6, 1.4 + Math.sin(t * 9) * 0.3, 6 - Math.cos(g) * 6], fov: 60 }; });
      else keys = samp(t => ({ pos: [Math.sin(t * 12) * 0.06, 1.6 + Math.abs(Math.sin(t * 12)) * 0.08, lerp(10, 2.5, t)], look: [0, 1.4, lerp(10, 2.5, t) - 5], fov: 60 }));
      o.ease = 'linear';
    }
    else { /* static 及不认识的预设 */
      const d = r.dist ?? 5; const pos = yawPos(r.yaw ?? 0, d, h);
      keys = [{ t: 0, pos, look: [0, ly, 0] }, { t: 1, pos, look: [0, ly, 0] }];
    }
    const base = { fov, roll: r.roll && p !== 'roll' ? r.roll : 0 };
    keys = keys.map(k => Object.assign({}, base, k));
    return Object.assign({ dur: 4, ease: 'inout', shake: 0, subject: 'still', rel: false, blur: 0 }, o,
      Object.fromEntries(['dur', 'ease', 'shake', 'subject', 'rel', 'cut'].filter(k => r[k] !== undefined).map(k => [k, r[k]])), { keys });
  }

  function camAt(R, t) {
    const K = R.keys; let i = 0;
    while (i < K.length - 2 && t > K[i + 1].t) i++;
    const a = K[i], b = K[i + 1] || a, u = b.t > a.t ? Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))) : 0;
    const v = (x, y) => x.map((q, j) => lerp(q, y[j], u));
    return { pos: v(a.pos, b.pos), look: v(a.look, b.look), fov: lerp(a.fov, b.fov, u), roll: lerp(a.roll || 0, b.roll || 0, u) };
  }
  function subjAt(R, t) {
    const m = R.subject;
    if (m === 'walk') return { x: lerp(-2.5, 2.5, t), rot: 90, face: 1 };
    if (m === 'run') return { x: lerp(-5, 5, t), rot: 90, face: 1 };
    if (m === 'car') return { x: lerp(-8, 8, t), rot: 90, car: 1 };
    if (m === 'spin') return { x: 0, rot: t * 360 };
    if (m === 'settle') { const u = Math.min(1, t / 0.35); return { x: 0, rot: -75 * Math.pow(1 - u, 3) }; }  // 入场转正：前 35% 从侧面快速转到正面（先快后慢），之后停稳；配 ease:'linear'
    return { x: 0, rot: 0 };
  }

  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = a => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

  const PILLARS = [[-4, 3, -5], [3.5, 4.5, -7], [-1.5, 2.5, -9], [6, 3, -3], [-7, 5, -8], [8, 2, -9], [-6, 2, 2], [7, 3.5, 3], [0.5, 6, -13], [-10, 4, -3]];

  function draw(ctx, W, H, R, t, col) {
    const e = (EASE[R.ease] || EASE.inout)(t), s = subjAt(R, e), c = camAt(R, e);
    let pos = c.pos.slice(), look = c.look.slice();
    if (R.rel) { pos[0] += s.x; look[0] += s.x; }
    if (R.shake) { const q = performance.now() / 1000, a = 0.07 * R.shake; look[0] += Math.sin(q * 7.3) * a + Math.sin(q * 13.1) * a * 0.5; look[1] += Math.sin(q * 9.1) * a + Math.sin(q * 17.7) * a * 0.4; pos[1] += Math.sin(q * 5.2) * a * 0.3; }
    const f = norm(sub(look, pos)); let r = norm(cross(f, Math.abs(f[1]) > 0.999 ? [0, 0, -1] : [0, 1, 0])); let u = cross(r, f);
    if (c.roll) { const g = c.roll * D, cr = Math.cos(g), sr = Math.sin(g); const r2 = r.map((x, i) => x * cr + u[i] * sr), u2 = u.map((x, i) => -r[i] * sr + x * cr); r = r2; u = u2; }
    const F = (H / 2) / Math.tan(c.fov * D / 2), NEAR = 0.15;
    const toCam = p => { const d = sub(p, pos); return [dot(d, r), dot(d, u), dot(d, f)]; };
    const line = (a, b) => {
      let A = toCam(a), B = toCam(b);
      if (A[2] < NEAR && B[2] < NEAR) return;
      if (A[2] < NEAR) { const k = (NEAR - A[2]) / (B[2] - A[2]); A = A.map((x, i) => lerp(x, B[i], k)); }
      if (B[2] < NEAR) { const k = (NEAR - B[2]) / (A[2] - B[2]); B = B.map((x, i) => lerp(x, A[i], k)); }
      ctx.moveTo(W / 2 + A[0] / A[2] * F, H / 2 - A[1] / A[2] * F); ctx.lineTo(W / 2 + B[0] / B[2] * F, H / 2 - B[1] / B[2] * F);
    };
    const flip = R.cut !== undefined && e >= R.cut;
    ctx.fillStyle = R.blur && t > 0.02 && t < 0.9 ? col.bgBlur : (flip ? col.bg2 : col.bg); ctx.fillRect(0, 0, W, H);
    ctx.lineWidth = 1; ctx.strokeStyle = col.grid; ctx.beginPath();
    for (let i = -14; i <= 14; i += 2) { line([i, 0, -14], [i, 0, 14]); line([-14, 0, i], [14, 0, i]); }
    ctx.stroke();
    ctx.strokeStyle = flip ? col.pillar2 : col.pillar; ctx.lineWidth = 1.4; ctx.beginPath();
    for (const [x0, hh, z] of PILLARS) { const x = flip ? -x0 : x0, w = 0.35; const b = [[x - w, z - w], [x + w, z - w], [x + w, z + w], [x - w, z + w]]; b.forEach((q, i) => { const n = b[(i + 1) % 4]; line([q[0], 0, q[1]], [q[0], hh, q[1]]); line([q[0], hh, q[1]], [n[0], hh, n[1]]); line([q[0], 0, q[1]], [n[0], 0, n[1]]); }); }
    { const x = 1.6, z = 2.2, w = 0.25, hh = 0.5; const b = [[x - w, z - w], [x + w, z - w], [x + w, z + w], [x - w, z + w]]; b.forEach((q, i) => { const n = b[(i + 1) % 4]; line([q[0], 0, q[1]], [q[0], hh, q[1]]); line([q[0], hh, q[1]], [n[0], hh, n[1]]); }); }
    ctx.stroke();
    // 主体
    ctx.strokeStyle = col.subject; ctx.lineWidth = 2; ctx.beginPath();
    const g0 = s.rot * D, P = (a, y, rad) => [s.x + Math.sin(a + g0) * rad, y, Math.cos(a + g0) * rad];
    if (s.car) { const L = 1.9, w = 0.8; const b = [[-w, -L], [w, -L], [w, L], [-w, L]].map(([a, bz]) => [s.x + bz, a]); b.forEach((q, i) => { const n = b[(i + 1) % 4]; line([q[0], 0.25, q[1]], [n[0], 0.25, n[1]]); line([q[0], 1.2, q[1]], [n[0], 1.2, n[1]]); line([q[0], 0.25, q[1]], [q[0], 1.2, q[1]]); }); }
    else {
      for (const y of [0.05, 0.6, 1.15, 1.6]) { const rad = y > 1.5 ? 0.2 : 0.3; for (let i = 0; i < 12; i++) line(P(i * 30 * D, y, rad), P((i + 1) * 30 * D, y, rad)); }
      for (let i = 0; i < 6; i++) { const a = i * 60 * D; line(P(a, 0.05, 0.3), P(a, 1.15, 0.3)); line(P(a, 1.15, 0.3), P(a, 1.6, 0.2)); line(P(a, 1.6, 0.2), [s.x, 1.72, 0]); }
    }
    ctx.stroke();
    if (!s.car) { const fc = toCam(P(0, 1.45, 0.31)); const ctr = toCam([s.x, 1.45, 0]); if (fc[2] > NEAR && fc[2] < ctr[2]) { ctx.fillStyle = col.face; ctx.beginPath(); ctx.arc(W / 2 + fc[0] / fc[2] * F, H / 2 - fc[1] / fc[2] * F, Math.max(2, 0.07 * F / fc[2]), 0, 7); ctx.fill(); } }
    // 俯视小图
    const mw = Math.min(110, W * 0.3), mx = W - mw - 6, my = 6, sc = mw / 30, O = [mx + mw / 2, my + mw / 2];
    ctx.fillStyle = col.map; ctx.fillRect(mx, my, mw, mw); ctx.strokeStyle = col.grid; ctx.lineWidth = 1; ctx.strokeRect(mx + .5, my + .5, mw, mw);
    const M = (x, z) => [Math.max(mx + 3, Math.min(mx + mw - 3, O[0] + x * sc)), Math.max(my + 3, Math.min(my + mw - 3, O[1] + z * sc))];
    ctx.strokeStyle = col.path; ctx.lineWidth = 1.5; ctx.beginPath();
    for (let i = 0; i <= 40; i++) { const tt = (EASE[R.ease] || EASE.inout)(i / 40), cc = camAt(R, tt), ss = subjAt(R, tt); const q = M(cc.pos[0] + (R.rel ? ss.x : 0), cc.pos[2]); i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); }
    ctx.stroke();
    const sp = M(s.x, 0); ctx.fillStyle = col.subject; ctx.beginPath(); ctx.arc(sp[0], sp[1], 3, 0, 7); ctx.fill();
    const cp = M(pos[0], pos[2]), ang = Math.atan2(f[2], f[0]), half = c.fov * D / 2 * 1.3, len = 16;
    ctx.fillStyle = col.cone; ctx.beginPath(); ctx.moveTo(cp[0], cp[1]); ctx.lineTo(cp[0] + Math.cos(ang - half) * len, cp[1] + Math.sin(ang - half) * len); ctx.lineTo(cp[0] + Math.cos(ang + half) * len, cp[1] + Math.sin(ang + half) * len); ctx.fill();
    ctx.fillStyle = col.path; ctx.beginPath(); ctx.arc(cp[0], cp[1], 3, 0, 7); ctx.fill();
    ctx.fillStyle = col.text; ctx.font = '10px sans-serif'; ctx.fillText('俯视 · 高 ' + pos[1].toFixed(1) + 'm · 视角 ' + Math.round(c.fov) + '°', mx + 4, my + mw + 12);
  }

  const DARK = { bg: '#f4f5f7', bg2: '#e9ecf1', bgBlur: 'rgba(244,245,247,0.18)', grid: '#cfd4dc', pillar: '#9aa3b2', pillar2: '#b497c2', subject: '#22262e', face: '#22262e', map: 'rgba(255,255,255,.85)', path: '#c2560a', cone: 'rgba(194,86,10,.28)', text: '#5d6470' };  // 名字没改，现在是浅色

  const live = new Map();
  let raf = 0;
  function tick() {
    const now = performance.now();
    for (const [cv, st] of live) {
      if (!cv.isConnected) { live.delete(cv); continue; }
      if (!st.on) continue;
      const total = st.R.dur + 1.2, q = ((now - st.t0) / 1000) % total;
      const t = Math.min(1, Math.max(0, (q - 0.5) / st.R.dur));
      draw(st.ctx, cv.width, cv.height, st.R, t, DARK);
    }
    raf = live.size ? requestAnimationFrame(tick) : 0;
  }
  function mount(cv, rig, opts) {
    const R = expand(rig || { preset: 'static' });
    const st = { R, ctx: cv.getContext('2d'), t0: performance.now(), on: !(opts && opts.paused) };
    live.set(cv, st);
    draw(st.ctx, cv.width, cv.height, R, (opts && opts.still) ?? 0.5, DARK);
    if (!raf) raf = requestAnimationFrame(tick);
    return { play() { st.on = true; st.t0 = performance.now(); }, stop() { st.on = false; draw(st.ctx, cv.width, cv.height, R, 0.5, DARK); }, frame(t) { st.on = false; draw(st.ctx, cv.width, cv.height, R, t, DARK); } };
  }
  window.Rig = { mount, expand };
})();
