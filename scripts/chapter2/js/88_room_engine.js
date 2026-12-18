/* A small real-time 3D renderer for the virtual rooms in 2.1 (WebGL 2, no libraries, works offline).
   Meshes are built from rounded boxes and turned profiles, lit by one sun with soft shadows, a sky
   and one lamp. Everything the agent does (scan, ring, beam, trail) is drawn by the fx pass. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const R = (Ch2.room = {});

  /* ---------- matrices (column major) and colours ---------- */
  const mul = (a, b) => {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c += 1) for (let r = 0; r < 4; r += 1) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    return o;
  };
  R.mul = (...list) => list.reduce(mul);
  R.I = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  R.T = (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]);
  R.S = (x, y = x, z = x) => new Float32Array([x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1]);
  R.Rx = a => new Float32Array([1, 0, 0, 0, 0, Math.cos(a), Math.sin(a), 0, 0, -Math.sin(a), Math.cos(a), 0, 0, 0, 0, 1]);
  R.Ry = a => new Float32Array([Math.cos(a), 0, -Math.sin(a), 0, 0, 1, 0, 0, Math.sin(a), 0, Math.cos(a), 0, 0, 0, 0, 1]);
  R.Rz = a => new Float32Array([Math.cos(a), Math.sin(a), 0, 0, -Math.sin(a), Math.cos(a), 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const unit = a => {
    const l = Math.hypot(a[0], a[1], a[2]) || 1;
    return [a[0] / l, a[1] / l, a[2] / l];
  };
  const lookAt = (eye, at, up) => {
    const z = unit(sub(eye, at));
    const x = unit(cross(up, z));
    const y = cross(z, x);
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]);
  };
  const perspective = (fov, aspect, near, far) => {
    const f = 1 / Math.tan(fov / 2);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, (2 * far * near) / (near - far), 0]);
  };
  const ortho = (s, near, far) => new Float32Array([1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, -2 / (far - near), 0, 0, 0, -(far + near) / (far - near), 1]);
  R.srgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255);
  R.linear = hex => R.srgb(hex).map(v => Math.pow(v, 2.2));

  /* ---------- mesh builder: pos3 normal3 colour3 material3(gloss, emission, pattern) ---------- */
  R.PAT = {none: 0, wood: 1, tile: 2, ground: 3, cloth: 4, screen: 6, glow: 7, carpet: 8};
  /* Shapes never change, so a second visit to the slide reuses them. */
  const built = new Map();
  R.shape = (name, make) => {
    if (!built.has(name)) built.set(name, R.build(make));
    return built.get(name);
  };
  R.build = make => {
    const out = [];
    let m = R.I;
    const push = (p, n, c, mat) => {
      const w = [0, 1, 2].map(i => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);
      const q = unit([0, 1, 2].map(i => m[i] * n[0] + m[4 + i] * n[1] + m[8 + i] * n[2]));
      out.push(w[0], w[1], w[2], q[0], q[1], q[2], c[0], c[1], c[2], mat[0], mat[1], mat[2]);
    };
    const style = ({c = "#ffffff", gloss = 0.15, emit = 0, pat = 0} = {}) => [typeof c === "string" ? R.linear(c) : c, [gloss, emit, pat]];
    const quad = (a, b, c, d, look) => [a, b, c, a, c, d].forEach(([p, n]) => push(p, n, look[0], look[1]));
    const b = {
      at(matrix, fn) {
        const keep = m;
        m = mul(m, matrix);
        fn(b);
        m = keep;
      },
      /* Rounded box: centred on x and z, standing on y. */
      box(x, y, z, w, h, d, r, s, seg = 2) {
        const look = style(s);
        const half = [w / 2, h / 2, d / 2];
        const centre = [x, y + h / 2, z];
        const rad = Math.min(r, ...half) || 0;
        const steps = a => {
          if (!rad) return [-a, a];
          const list = [];
          for (let i = 0; i <= seg; i += 1) list.push(-a + (rad * i) / seg);
          return [...list, ...list.map(v => -v).reverse()];
        };
        for (let axis = 0; axis < 3; axis += 1) {
          const u = (axis + 1) % 3;
          const v = (axis + 2) % 3;
          const us = steps(half[u]);
          const vs = steps(half[v]);
          [-1, 1].forEach(side => {
            const point = (i, j) => {
              const p = [0, 0, 0];
              p[axis] = side * half[axis];
              p[u] = us[i];
              p[v] = vs[j];
              if (!rad) {
                const n = [0, 0, 0];
                n[axis] = side;
                return [p.map((k, q) => k + centre[q]), n];
              }
              const inner = p.map((k, q) => Math.max(-(half[q] - rad), Math.min(half[q] - rad, k)));
              const n = unit(sub(p, inner));
              return [inner.map((k, q) => k + n[q] * rad + centre[q]), n];
            };
            for (let i = 0; i < us.length - 1; i += 1) for (let j = 0; j < vs.length - 1; j += 1) if (us[i + 1] - us[i] > 1e-6 && vs[j + 1] - vs[j] > 1e-6) quad(point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1), look);
          });
        }
      },
      /* Turned profile [[radius, y], ...] from bottom to top. */
      lathe(x, y, z, profile, s, {seg = 40, from = 0, to = Math.PI * 2} = {}) {
        const look = style(s);
        const normals = profile.slice(1).map((p, i) => {
          const dr = p[0] - profile[i][0];
          const dy = p[1] - profile[i][1];
          const l = Math.hypot(dr, dy) || 1;
          return [dy / l, -dr / l];
        });
        const soft = (a, o) => (o && a[0] * o[0] + a[1] * o[1] > 0.6 ? [a[0] + o[0], a[1] + o[1]] : a);
        normals.forEach((n, i) => {
          const ends = [[profile[i], soft(n, normals[i - 1])], [profile[i + 1], soft(n, normals[i + 1])]];
          for (let k = 0; k < seg; k += 1) {
            const at = (e, q) => {
              const a = from + ((to - from) * q) / seg;
              const [[r, h], [nr, ny]] = ends[e];
              return [[x + Math.cos(a) * r, y + h, z + Math.sin(a) * r], [Math.cos(a) * nr, ny, Math.sin(a) * nr]];
            };
            quad(at(0, k), at(0, k + 1), at(1, k + 1), at(1, k), look);
          }
        });
      },
      disc(x, y, z, r, h, f, s, more) {
        b.lathe(x, y, z, R.puck(r, h, f), s, more);
      },
      ball(x, y, z, rx, ry, s, more) {
        b.lathe(x, y, z, Array.from({length: 17}, (_, i) => [Math.sin((i / 16) * Math.PI) * rx, -Math.cos((i / 16) * Math.PI) * ry]), s, more);
      },
      tube(p, q, r, s, seg = 12) {
        const look = style(s);
        const axis = unit(sub(q, p));
        const side = unit(cross(axis, Math.abs(axis[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
        const other = cross(axis, side);
        const at = (end, k) => {
          const a = (k / seg) * Math.PI * 2;
          const n = side.map((v, i) => v * Math.cos(a) + other[i] * Math.sin(a));
          return [end.map((v, i) => v + n[i] * r), n];
        };
        for (let k = 0; k < seg; k += 1) quad(at(p, k), at(p, k + 1), at(q, k + 1), at(q, k), look);
      },
      /* Flat quad with its own normal; for screens the colour carries the texture position. */
      screen(x, y, z, w, h) {
        const look = [0, 0, R.PAT.screen];
        const at = (u, v) => [x + (u - 0.5) * w, y + v * h, z];
        [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]].forEach(([u, v]) => push(at(u, v), [0, 0, 1], [u, 1 - v, 0], look));
      },
      dial(r) {
        const at = a => [[Math.cos(a) * r, Math.sin(a) * r, 0], [0.5 + Math.cos(a) * 0.5, 0.5 - Math.sin(a) * 0.5, 0]];
        for (let i = 0; i < 72; i += 1) [[[0, 0, 0], [0.5, 0.5, 0]], at((i / 72) * Math.PI * 2), at(((i + 1) / 72) * Math.PI * 2)].forEach(([p, uv]) => push(p, [0, 0, 1], uv, [0, 0, R.PAT.screen]));
      },
      floor(x0, z0, x1, z1, y, s) {
        const look = style(s);
        const at = (x, z) => [[x, y, z], [0, 1, 0]];
        quad(at(x0, z0), at(x1, z0), at(x1, z1), at(x0, z1), look);
      },
      /* A flat road along [x, z] points. */
      road(points, y, width, s) {
        const look = style(s);
        const side = points.map((p, i) => {
          const a = points[Math.max(0, i - 1)];
          const c = points[Math.min(points.length - 1, i + 1)];
          const l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1;
          return [(-(c[1] - a[1]) / l) * (width / 2), ((c[0] - a[0]) / l) * (width / 2)];
        });
        const at = (i, k) => [[points[i][0] + side[i][0] * k, y, points[i][1] + side[i][1] * k], [0, 1, 0]];
        for (let i = 0; i < points.length - 1; i += 1) quad(at(i, -1), at(i, 1), at(i + 1, 1), at(i + 1, -1), look);
      },
      /* Wall panel in the x-y plane with rectangular openings [x0, y0, x1, y1]. */
      wall(x0, x1, h, z, d, s, holes = []) {
        const xs = [...new Set([x0, x1, ...holes.flatMap(o => [o[0], o[2]])])].sort((p, q) => p - q);
        xs.slice(1).forEach((x, i) => {
          const left = xs[i];
          let y = 0;
          holes.filter(o => o[0] <= left && o[2] >= x).sort((p, q) => p[1] - q[1]).forEach(o => {
            if (o[1] > y) b.box((left + x) / 2, y, z, x - left, o[1] - y, d, 0, s);
            y = o[3];
          });
          if (h > y) b.box((left + x) / 2, y, z, x - left, h - y, d, 0, s);
        });
      },
      leaf(x, y, z, turn, length, width, droop, s) {
        const look = style(s);
        const rows = Array.from({length: 8}, (_, i) => {
          const t = i / 7;
          const out1 = Math.sin(t * droop) * length * 0.62;
          const up = (Math.sin(t * Math.PI * 0.62) * 0.95 - t * t * droop * 0.28) * length;
          return {c: [x + Math.cos(turn) * out1, y + up, z + Math.sin(turn) * out1], w: width * Math.sin(Math.min(1, t * 1.02 + 0.08) * Math.PI)};
        });
        const edge = [-Math.sin(turn), 0, Math.cos(turn)];
        rows.slice(1).forEach((row, i) => {
          const a = rows[i];
          const n = unit(cross(edge, sub(row.c, a.c)));
          const p = (q, k) => [q.c.map((v, j) => v + edge[j] * q.w * k), n.map((v, j) => v + edge[j] * k * 0.45)];
          quad(p(a, -1), p(a, 1), p(row, 1), p(row, -1), look);
        });
      },
    };
    make(b);
    return new Float32Array(out);
  };
  R.puck = (r, h, f, n = 5) => {
    const arc = (cy, a0) => Array.from({length: n + 1}, (_, i) => {
      const a = a0 + (i / n) * (Math.PI / 2);
      return [r - f + Math.cos(a) * f, cy + Math.sin(a) * f];
    });
    return [[0, 0], ...arc(f, -Math.PI / 2), ...arc(h - f, 0), [0, h]];
  };

  /* ---------- shaders ---------- */
  const VS = `#version 300 es
  layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec3 aC; layout(location=3) in vec3 aM;
  layout(location=4) in vec4 iP; layout(location=5) in vec4 iC;
  uniform mat4 uM,uVP,uL; out vec3 vP,vN,vC,vM; out vec4 vS; out float vE;
  void main(){ vec3 w=(uM*vec4(aP*iP.w,1.)).xyz+iP.xyz; vP=w; vN=mat3(uM)*aN; vC=aM.z>5.5&&aM.z<6.5?aC:aC*iC.rgb; vM=aM; vE=aM.y+iC.a; vS=uL*vec4(w+normalize(vN)*.012,1.); gl_Position=uVP*vec4(w,1.); }`;
  const FS = `#version 300 es
  precision highp float; precision highp sampler2DShadow;
  in vec3 vP,vN,vC,vM; in vec4 vS; in float vE; out vec4 o;
  uniform vec3 uEye,uSun,uSunC,uSky,uBounce,uGlow,uLampP,uLampC,uBg; uniform vec4 uArea; uniform int uSoft; uniform sampler2DShadow uSh; uniform sampler2D uAO,uTex;
  float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  float shadow(){ vec3 s=vS.xyz*.5+.5; if(any(lessThan(s,vec3(0)))||any(greaterThan(s,vec3(1)))) return 1.; float v=0.,n=0.; vec2 px=3.2/float(uSoft)/vec2(textureSize(uSh,0));
    for(int i=-uSoft;i<=uSoft;i++) for(int j=-uSoft;j<=uSoft;j++){ v+=texture(uSh,vec3(s.xy+vec2(i,j)*px,s.z-.0012)); n+=1.; } return v/n; }
  vec3 env(vec3 d){ vec3 c=mix(uBounce*.8,uSky*1.15,smoothstep(-.25,.55,d.y)); float box=smoothstep(.42,.5,d.y)*smoothstep(.95,.86,d.y)*smoothstep(.5,.42,abs(d.x+.15)); return c+box*1.5; }
  vec3 tone(vec3 c){ float a=.8-.04,d=.15; float x=min(c.r,min(c.g,c.b)); float off=x<.08?x-6.25*x*x:.04; c-=off; float p=max(c.r,max(c.g,c.b)); if(p<a) return c; float k=1.-a; float np=1.-k*k/(p+k-a); c*=np/p; float g=1.-1./(d*(p-np)+1.); return mix(c,vec3(np),g); }
  void main(){
    int pat=int(vM.z+.5); vec3 V=normalize(uEye-vP); vec3 N=normalize(vN); if(dot(N,V)<-.1) N=-N;
    vec3 base=vC; float gloss=vM.x; float emit=vE; float ao=1.;
    if(pat==6){ o=vec4(texture(uTex,vC.xy).rgb,1.); return; }
    vec2 q=(vP.xz-uArea.xy)/(uArea.zw-uArea.xy); bool in01=all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)));
    float sh=shadow();
    if(pat==3){ float occ=in01?texture(uAO,q).r:1.; vec2 g=abs(fract(vP.xz*1.25+.5)-.5)/fwidth(vP.xz*1.25); float line=1.-min(min(g.x,g.y),1.); float far=smoothstep(11.,4.,length(vP.xz*vec2(.8,1.2)));
      vec3 c=mix(uBg,vC,far); c=mix(c,c*vec3(.70,.76,.86),(1.-sh)*far*.75); c*=mix(1.,.82+.18*occ,far); c=mix(c,c*.93,line*far*.5); o=vec4(c,1.); return; }
    if(pat==1){ vec2 p=vP.xz; float row=floor(p.y/.17); float shift=h21(vec2(row,3.))*1.7; float col=floor((p.x+shift)/1.5); float tn=h21(vec2(row,col)); vec2 f=vec2(fract((p.x+shift)/1.5)*1.5,fract(p.y/.17)*.17); float gap=min(min(f.x,1.5-f.x),min(f.y,.17-f.y));
      float grain=noise(vec2(p.x*3.+tn*40.,p.y*60.))*.5+noise(vec2(p.x*9.+tn*9.,p.y*140.))*.5; base*=.84+.2*tn+.16*(grain-.5); base*=mix(.72,1.,smoothstep(.0,.006+fwidth(p.y)*.6,gap)); gloss*=.8+.4*grain; }
    if(pat==2){ vec2 f=abs(fract(vP.xz/.55)-.5)*.55; float gap=.275-max(f.x,f.y); base*=mix(.86,1.,smoothstep(.0,.006+fwidth(vP.x),gap))*(.97+.05*h21(floor(vP.xz/.55))); }
    if(pat==4){ float n=noise((vP.xy+vP.zz*1.3)*95.)*.6+noise((vP.xz+vP.yy)*42.)*.4; base*=.88+.24*n; }
    if(pat==8){ float n=noise(vP.xz*70.); base*=.86+.28*n; float e=abs(fract(vP.z*3.2+sin(vP.x*9.)*.03)-.5); base*=.95+.09*smoothstep(.2,.28,e); }
    if(in01&&N.y>.8&&vP.y<.03) ao=texture(uAO,q).r; else ao=mix(.62,1.,smoothstep(-.02,.42,vP.y+max(N.y,0.)*.5));
    if(pat==7){ base=uGlow; emit=1.; }
    float nl=max(dot(N,uSun),0.); vec3 amb=mix(uBounce,uSky,N.y*.5+.5)*ao;
    vec3 L=uLampP-vP; float d2=dot(L,L); vec3 lamp=uLampC*max(dot(N,normalize(L))*.75+.25,0.)/(1.+d2*2.2);
    vec3 c=base*(uSunC*nl*sh+amb+lamp);
    vec3 H=normalize(uSun+V); float power=mix(8.,420.,gloss*gloss); float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);
    c+=uSunC*sh*nl*pow(max(dot(N,H),0.),power)*(power+8.)*.012*mix(.08,1.,gloss);
    c+=env(reflect(-V,N))*F*gloss*ao*1.15;
    c=tone(c); c=pow(max(c,0.),vec3(1./2.2));
    vec3 lit=pat==7?uGlow:pow(vC,vec3(1./2.2)); o=vec4(mix(c,lit,clamp(emit,0.,1.)),1.);
  }`;
  const SHADOW_FS = `#version 300 es
  precision mediump float; void main(){}`;
  const FXV = `#version 300 es
  layout(location=0) in vec3 aP; layout(location=1) in vec4 aU; uniform mat4 uVP; out vec4 vU; void main(){ vU=aU; gl_Position=uVP*vec4(aP,1.); }`;
  const FXF = `#version 300 es
  precision highp float; in vec4 vU; out vec4 o; uniform int uMode; uniform vec3 uC[4]; uniform vec4 uP;
  void main(){ float a=0.; vec3 c=uC[0];
    if(uMode==0){ float q=clamp(vU.x*4.,0.,3.999); int s=int(q); float f=fract(q); float on=step(q,uP.x); c=mix(vec3(.55,.62,.72),s==0?uC[0]:s==1?uC[1]:s==2?uC[2]:uC[3],on); float e=fwidth(q)*1.2; float gap=smoothstep(.03,.03+e,f)*smoothstep(.97,.97-e,f); float w=fwidth(vU.y)*1.2; a=(on>.5?1.:.32)*gap*smoothstep(0.,w,vU.y)*smoothstep(1.,1.-w,vU.y)*uP.y; }
    else if(uMode==1){ float d=uP.x-vU.x; if(d<0.) discard; float beam=exp(-d*10.); float edge=smoothstep(.95,1.,vU.y); float ring=smoothstep(.06,.0,abs(fract(vU.z*1.6)-.5)-.44); a=(beam*.5+.13+edge*.45+ring*.10)*uP.y*smoothstep(.0,.16,vU.y); }
    else if(uMode==2){ a=uP.y*step(vU.x,uP.x); }
    else if(uMode==3){ float s=vU.y*2.-1.; float core=exp(-s*s*7.); float dash=.35+.65*smoothstep(.35,.0,abs(fract(vU.z-uP.x)-.5)); a=core*dash*uP.y*step(vU.x,uP.z)*smoothstep(uP.w-.001,uP.w+.06,vU.x+.0001); }
    else if(uMode==4){ a=pow(max(0.,1.-length(vU.xy)),2.)*uP.y; }
    else { float r=vU.y; float w=abs(fract(r*2.5+uP.x)-.5)*2.; a=smoothstep(.45,.0,w)*uP.y*smoothstep(1.,.55,r)*smoothstep(.0,.25,r); }
    if(a<.003) discard; o=vec4(c*a,a); }`;

  /* ---------- engine ---------- */
  R.engine = (canvas, {onLost = () => {}} = {}) => {
    const gl = canvas.getContext("webgl2", {antialias: true, alpha: false, stencil: true, powerPreference: "high-performance"});
    if (!gl) return null;
    const program = (vs, fs) => {
      const p = gl.createProgram();
      [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(([type, source]) => {
        const s = gl.createShader(type);
        gl.shaderSource(s, source);
        gl.compileShader(s);
        gl.attachShader(p, s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s));
      });
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
      const u = {};
      const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0;
      for (let i = 0; i < n; i += 1) {
        const name = gl.getActiveUniform(p, i).name;
        u[name.replace("[0]", "")] = gl.getUniformLocation(p, name);
      }
      return {p, u};
    };
    const main = program(VS, FS);
    const depth = program(VS, SHADOW_FS);
    const fx = program(FXV, FXF);
    const SIZE = 2048;
    const shadowTex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, shadowTex);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SIZE, SIZE);
    [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    const shadowFb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadowTex, 0);
    gl.drawBuffers([gl.NONE]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const instanceBuffer = gl.createBuffer();
    const fxVao = gl.createVertexArray();
    const fxBuffer = gl.createBuffer();
    gl.bindVertexArray(fxVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, fxBuffer);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 28, 0);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 28, 12);
    gl.bindVertexArray(null);
    const blank = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, blank);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));

    let lost = false;
    const lose = event => {
      event.preventDefault();
      lost = true;
      onLost();
    };
    canvas.addEventListener("webglcontextlost", lose);
    /* Slow machines get fewer pixels instead of fewer frames. */
    let quality = 1;
    let slow = 0;

    const api = {
      get lost() { return lost; },
      mesh(data) {
        const vao = gl.createVertexArray();
        gl.bindVertexArray(vao);
        gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
        gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
        for (let i = 0; i < 4; i += 1) {
          gl.enableVertexAttribArray(i);
          gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 48, i * 12);
        }
        gl.bindVertexArray(null);
        return {vao, count: data.length / 12};
      },
      /* Soft contact shading on the floor, worked out once from the furniture footprints [x, z, w, d, strength]. */
      contact(area, rects) {
        const [x0, z0, x1, z1] = area;
        const w = 320;
        const h = Math.max(8, Math.round((w * (z1 - z0)) / (x1 - x0)));
        const data = new Uint8Array(w * h * 4);
        for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) {
          const x = x0 + ((i + 0.5) / w) * (x1 - x0);
          const z = z0 + ((j + 0.5) / h) * (z1 - z0);
          let ao = 1;
          rects.forEach(([cx, cz, rw, rd, k = 0.5]) => {
            const d = Math.hypot(Math.max(0, Math.abs(x - cx) - rw / 2), Math.max(0, Math.abs(z - cz) - rd / 2));
            ao *= 1 - k * Math.exp(-d / 0.16);
          });
          data.set([ao * 255, ao * 255, ao * 255, 255], (j * w + i) * 4);
        }
        const tex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
        [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
        return {tex, area};
      },
      /* A 2D canvas used as a screen inside the room; it is redrawn only when its key changes. */
      display(w, h, draw) {
        const page = document.createElement("canvas");
        page.width = w;
        page.height = h;
        const ctx = page.getContext("2d");
        const tex = gl.createTexture();
        let key = null;
        return {
          tex,
          show(next, ...args) {
            if (next === key) return tex;
            key = next;
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            draw(ctx, ...args);
            gl.bindTexture(gl.TEXTURE_2D, tex);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, page);
            gl.generateMipmap(gl.TEXTURE_2D);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
            return tex;
          },
        };
      },
      camera({at, yaw, pitch, dist, fov = 0.46}, aspect) {
        const eye = [at[0] + Math.sin(yaw) * Math.cos(pitch) * dist, at[1] + Math.sin(pitch) * dist, at[2] + Math.cos(yaw) * Math.cos(pitch) * dist];
        const view = lookAt(eye, at, [0, 1, 0]);
        const vp = mul(perspective(fov, aspect, 0.2, 60), view);
        return {
          eye,
          vp,
          right: [view[0], view[4], view[8]],
          up: [view[1], view[5], view[9]],
          project(p) {
            const c = [0, 1, 3].map(i => vp[i] * p[0] + vp[4 + i] * p[1] + vp[8 + i] * p[2] + vp[12 + i]);
            return [(c[0] / c[2]) * 0.5 + 0.5, 0.5 - (c[1] / c[2]) * 0.5];
          },
        };
      },
      /* items: {mesh, m, glow, tex, inst, shadow} and effects: {mode, data, colors, p}. */
      render({items, effects, cam, light, contact}) {
        if (lost) return;
        const started = performance.now();
        const dpr = Math.min(2, window.devicePixelRatio || 1) * quality;
        const w = Math.max(2, Math.round(canvas.clientWidth * dpr));
        const h = Math.max(2, Math.round(canvas.clientHeight * dpr));
        if (canvas.width !== w || canvas.height !== h) {
          canvas.width = w;
          canvas.height = h;
        }
        const sun = unit(light.sun);
        const centre = light.centre || [0, 0.5, 0];
        const lvp = mul(ortho(light.reach || 5, 1, 30), lookAt(centre.map((v, i) => v + sun[i] * 15), centre, [0, 1, 0]));
        const draw = (prog, item) => {
          gl.uniformMatrix4fv(prog.u.uM, false, item.m || R.I);
          gl.bindVertexArray(item.mesh.vao);
          if (item.inst) {
            gl.bindBuffer(gl.ARRAY_BUFFER, instanceBuffer);
            gl.bufferData(gl.ARRAY_BUFFER, item.inst, gl.DYNAMIC_DRAW);
            [4, 5].forEach((slot, i) => {
              gl.enableVertexAttribArray(slot);
              gl.vertexAttribPointer(slot, 4, gl.FLOAT, false, 32, i * 16);
              gl.vertexAttribDivisor(slot, 1);
            });
            gl.drawArraysInstanced(gl.TRIANGLES, 0, item.mesh.count, item.inst.length / 8);
          } else {
            gl.disableVertexAttribArray(4);
            gl.disableVertexAttribArray(5);
            gl.vertexAttrib4f(4, 0, 0, 0, 1);
            gl.vertexAttrib4f(5, 1, 1, 1, 0);
            gl.drawArrays(gl.TRIANGLES, 0, item.mesh.count);
          }
        };
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(true);
        gl.disable(gl.BLEND);
        gl.bindFramebuffer(gl.FRAMEBUFFER, shadowFb);
        gl.viewport(0, 0, SIZE, SIZE);
        gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.useProgram(depth.p);
        gl.uniformMatrix4fv(depth.u.uVP, false, lvp);
        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1.5, 3);
        items.forEach(item => item.shadow !== false && draw(depth, item));
        gl.disable(gl.POLYGON_OFFSET_FILL);

        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
        gl.viewport(0, 0, w, h);
        gl.clearColor(...light.bg, 1);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
        gl.useProgram(main.p);
        const u = main.u;
        gl.uniformMatrix4fv(u.uVP, false, cam.vp);
        gl.uniformMatrix4fv(u.uL, false, lvp);
        gl.uniform3fv(u.uEye, cam.eye);
        gl.uniform3fv(u.uSun, sun);
        gl.uniform3fv(u.uSunC, light.sunColor);
        gl.uniform3fv(u.uSky, light.sky);
        gl.uniform3fv(u.uBounce, light.bounce);
        gl.uniform3fv(u.uBg, light.bg);
        gl.uniform3fv(u.uLampP, light.lamp || [0, 50, 0]);
        gl.uniform3fv(u.uLampC, light.lampColor || [0, 0, 0]);
        gl.uniform4fv(u.uArea, contact.area);
        gl.uniform1i(u.uSoft, quality < 0.9 ? 1 : 2);
        [[u.uSh, shadowTex], [u.uAO, contact.tex], [u.uTex, blank]].forEach(([slot, tex], i) => {
          gl.activeTexture(gl.TEXTURE0 + i);
          gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.uniform1i(slot, i);
        });
        items.forEach(item => {
          gl.bindTexture(gl.TEXTURE_2D, item.tex || blank);
          gl.uniform3fv(u.uGlow, item.glow || [1, 1, 1]);
          draw(main, item);
        });

        gl.useProgram(fx.p);
        gl.uniformMatrix4fv(fx.u.uVP, false, cam.vp);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        gl.depthMask(false);
        gl.bindVertexArray(fxVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, fxBuffer);
        effects.forEach(e => {
          if (!e.data.length) return;
          /* A trail crosses itself, so each pixel takes its tint only once. */
          gl[e.mode === 2 ? "enable" : "disable"](gl.STENCIL_TEST);
          gl.stencilFunc(gl.EQUAL, 0, 255);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
          gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(e.data), gl.DYNAMIC_DRAW);
          gl.uniform1i(fx.u.uMode, e.mode);
          gl.uniform3fv(fx.u.uC, [0, 1, 2, 3].flatMap(i => e.colors[i] || e.colors[0]));
          gl.uniform4fv(fx.u.uP, e.p);
          gl.drawArrays(gl.TRIANGLES, 0, e.data.length / 7);
        });
        gl.disable(gl.STENCIL_TEST);
        gl.depthMask(true);
        gl.bindVertexArray(null);
        slow = performance.now() - started > 45 ? slow + 1 : Math.max(0, slow - 0.2);
      },
      /* Called with the real time between frames while something is moving. */
      pace(ms) {
        if (ms > 50 && ms < 3000) slow += ms > 150 ? 4 : 1;
        else slow = Math.max(0, slow - 0.5);
        if (slow > 12 && quality > 0.45) {
          quality *= 0.75;
          slow = 0;
        }
      },
      destroy() {
        canvas.removeEventListener("webglcontextlost", lose);
        lost = true;
        const ext = gl.getExtension("WEBGL_lose_context");
        if (ext) ext.loseContext();
      },
    };
    return api;
  };

  /* Move the camera so that a box [x0, y0, z0, x1, y1, z1] fills a window of the picture (fractions). */
  R.fit = (engine, shot, [x0, y0, z0, x1, y1, z1], [left, top, right, bottom], aspect) => {
    const corners = [x0, x1].flatMap(x => [y0, y1].flatMap(y => [z0, z1].map(z => [x, y, z])));
    const out = {...shot, at: [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]};
    for (let i = 0; i < 40; i += 1) {
      const cam = engine.camera(out, aspect);
      const seen = corners.map(cam.project);
      const [ax, bx, ay, by] = [Math.min(...seen.map(p => p[0])), Math.max(...seen.map(p => p[0])), Math.min(...seen.map(p => p[1])), Math.max(...seen.map(p => p[1]))];
      const high = 2 * Math.tan((out.fov || 0.46) / 2) * out.dist;
      const dx = ((ax + bx) / 2 - (left + right) / 2) * high * aspect;
      const dy = ((ay + by) / 2 - (top + bottom) / 2) * high;
      out.at = out.at.map((v, k) => v + cam.right[k] * dx - cam.up[k] * dy);
      out.dist *= 1 + (Math.max((bx - ax) / (right - left), (by - ay) / (bottom - top)) - 1) * 0.8;
    }
    return out;
  };

  /* ---------- effect shapes: pos3 + uv4 per vertex ---------- */
  const strip = rows => rows.slice(1).flatMap((row, i) => {
    const [a, b] = rows[i];
    const [d, c] = row;
    return [...a, ...b, ...c, ...a, ...c, ...d];
  });
  /* A band around `at` in the plane of axes x and y; it starts at the top and runs clockwise. */
  R.band = (at, x, y, r0, r1, n = 96) =>
    strip(Array.from({length: n + 1}, (_, i) => {
      const a = (i / n) * Math.PI * 2;
      return [[r0, 0], [r1, 1]].map(([r, v]) => [...at.map((p, k) => p + (x[k] * Math.sin(a) + y[k] * Math.cos(a)) * r), i / n, v, 0, 0]);
    }));
  /* Ribbon lying on the floor along [x, z] points. */
  R.ribbon = (points, y, width) => {
    const total = points.length - 1;
    return strip(points.map(([x, z], i) => {
      const a = points[Math.max(0, i - 1)];
      const b = points[Math.min(total, i + 1)];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const n = [(-(b[1] - a[1]) / l) * (width / 2), ((b[0] - a[0]) / l) * (width / 2)];
      return [[x + n[0], y, z + n[1], i / total, 0, 0, 0], [x - n[0], y, z - n[1], i / total, 1, 0, 0]];
    }));
  };
  /* Beam through 3D points, always turned towards the camera; dashes are `every` metres apart. */
  R.beam = (points, cam, width, every = 0.35) => {
    let run = 0;
    const lengths = points.map((p, i) => (run += i ? Math.hypot(...sub(p, points[i - 1])) : 0));
    return strip(points.map((p, i) => {
      const along = sub(points[Math.min(points.length - 1, i + 1)], points[Math.max(0, i - 1)]);
      const side = unit(cross(along, sub(cam.eye, p)));
      return [-1, 1].map(k => [...p.map((v, j) => v + side[j] * k * (width / 2)), lengths[i] / run, (k + 1) / 2, lengths[i] / every, 0]);
    }));
  };
  R.glow = (at, cam, size) => {
    const c = (u, v) => [...at.map((p, i) => p + cam.right[i] * u * size + cam.up[i] * v * size), u, v, 0, 0];
    return [c(-1, -1), c(1, -1), c(1, 1), c(-1, -1), c(1, 1), c(-1, 1)].flat();
  };
})();
