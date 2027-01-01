// THE SETS of the cut scenes: places built and lit in Blender (blender/sets.py). All their light is already in the picture, so a whole street costs two or three draws.
// Around it live things: sky, shadow of the actors, mirror of water or polished floor, rain, people.
import * as THREE from 'three'
const DEC = 'vec3 dec(vec3 c,float k){return pow(c,vec3(2.2))*k;}'
const HAZE = 'uniform vec4 uHaze;vec3 haze(vec3 c,vec3 w){return mix(c,uHaze.rgb,1.-exp(-max(0.,distance(w,cameraPosition)-7.)*uHaze.a));}'
// what each place needs beside its picture: sky file, brightness, haze (colour, strength), light of the actors, strength of the floor mirror
export const PLACE = {
  flood: { sky: 'overcast', gain: 1.4, haze: [.36, .39, .41, .009], sun: [0xdfe8f0, 1.1], env: 1.1, water: 1.02, rain: 1 },
  zoo: { sky: 'moon', gain: 1.7, haze: [.02, .03, .05, .004], sun: [0xffc88a, 1.5], env: .7 },
  street: { sky: 'sunset', gain: 1.6, haze: [.42, .26, .2, .006], sun: [0xffa868, 3.6], env: 1.5, shade: .55, floor: [.16, 1] },
  morning: { sky: 'day', gain: 1.45, haze: [.5, .52, .55, .003], sun: [0xffd9a0, 5.2], env: 1.25, shade: .6 },
  mrt: { sky: 'dusk', gain: 1.3, haze: [.2, .21, .28, .003], sun: [0xe8f2ff, 3.6], env: 1.2, shade: .4, floor: [.5, 0] },
}
export class Sets {
  constructor(view, low) { this.v = view; this.low = low; this.all = {}; this.now = null; this.rt = new THREE.WebGLRenderTarget(low ? 400 : 960, low ? 200 : 480, { type: THREE.HalfFloatType }); this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = this.cam.matrixWorldAutoUpdate = false; this.M = new THREE.Matrix4(); this.T = { value: 0 } }
  load(name) { return this.all[name] ||= this.fetch(name).then((s) => (this.all[name].set = s)).catch((e) => { delete this.all[name]; console.warn('set', name, e) }) }
  get(name) { return this.all[name]?.set }
  async fetch(name) {
    const P = PLACE[name], tl = new THREE.TextureLoader(), pic = (f) => tl.loadAsync(`assets/sets/${f}.webp`).then((t) => { t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.anisotropy = 8; return t }), [buf, map, sky] = await Promise.all([fetch(`assets/sets/${name}.bin`).then((r) => { if (!r.ok) throw Error(r.status); return r.arrayBuffer() }), pic(name + (this.low ? '_s' : '')), pic('sky_' + P.sky)])
    const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), g = new THREE.Group(), set = { P, g, head, floats: {}, name }; let at = 4 + n; map.generateMipmaps = true; sky.generateMipmaps = false; sky.minFilter = THREE.LinearFilter; sky.wrapS = THREE.RepeatWrapping
    const U = { tM: { value: map }, uK: { value: head.K * P.gain }, uHaze: { value: new THREE.Vector4(...P.haze) } }
    const mat = (thin) => new THREE.ShaderMaterial({ uniforms: U, side: thin ? THREE.DoubleSide : THREE.FrontSide, vertexShader: (thin ? 'attribute vec3 tint;varying vec3 vC;' : 'attribute vec2 place;varying vec2 vU;') + 'varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;' + (thin ? 'vC=tint;' : 'vU=place;') + 'gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: (thin ? 'varying vec3 vC;' : 'varying vec2 vU;uniform sampler2D tM;') + 'varying vec3 vW;uniform float uK;' + DEC + HAZE + `void main(){gl_FragColor=vec4(haze(dec(${thin ? 'vC' : 'texture2D(tM,vU).rgb'},uK),vW),1.);}` }), solid = mat(false), fine = mat(true)
    for (const m of head.mesh) {
      const q = new THREE.BufferGeometry(), I = new Uint32Array(buf, at, m.i); at += m.i * 4; const p = new Uint16Array(buf, at, m.n * 4); at += m.n * 8; const x = new Uint16Array(buf, at, m.n * 2); at += m.n * 4; q.setIndex(new THREE.BufferAttribute(I, 1)); const thin = m.name === 'thin', A = new THREE.InterleavedBuffer(p, 4); q.setAttribute('position', new THREE.InterleavedBufferAttribute(A, 3, 0, true))
      if (thin) { const c = new Uint8Array(m.n * 4); for (let i = 0; i < m.n; i++) { c[i * 4] = x[i * 2] & 255; c[i * 4 + 1] = x[i * 2] >> 8; c[i * 4 + 2] = x[i * 2 + 1] } q.setAttribute('tint', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(c, 4), 3, 0, true)) } else q.setAttribute('place', new THREE.BufferAttribute(x, 2, true))
      const k = new THREE.Mesh(q, thin ? fine : solid); k.scale.fromArray(m.size.map((v) => v || 1e-4)); k.position.fromArray(m.lo); k.frustumCulled = false; if (m.name.startsWith('float_')) { const f = new THREE.Group(), c = m.lo.map((v, i) => v + m.size[i] / 2); c[1] = P.water; f.position.fromArray(c); k.position.sub(f.position); f.add(k); f.home = f.position.clone(); g.add(f); set.floats[m.name.slice(6)] = f } else g.add(k)
    }
    // sky: the same photo that lit the set, turned the same way
    const dome = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { tM: { value: sky }, uK: U.uK, uR: { value: head.turn / 6.2831853 } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;uniform sampler2D tM;uniform float uK,uR;' + DEC + 'void main(){vec3 n=normalize(d);float u=atan(n.z,n.x)/6.2831853+.5-uR;gl_FragColor=vec4(dec(texture2D(tM,vec2(u,1.-max(asin(n.y),0.)/1.5707963)).rgb,uK),1.);}' })); dome.frustumCulled = false; dome.renderOrder = -2; set.dome = dome; g.add(dome)
    if (P.shade) { const s = new THREE.Mesh(new THREE.PlaneGeometry(24, 12).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: P.shade, color: 0x120c08 })); s.position.set(0, .018, 1); s.receiveShadow = true; s.renderOrder = 1; g.add(s); set.shade = s }
    if (P.water || P.floor) { set.pool = this.pool(P); g.add(set.pool) } if (P.rain) { set.rain = this.rain(); g.add(set.rain) }
    return set
  }
  // once, in the dark before the scene: picture to the graphics card, light of the place for the actors, its people
  warm(name) {
    const set = this.get(name); if (!set) return; for (const k of set.g.children) { const t = k.material?.uniforms?.tM?.value; if (t) this.v.r.initTexture(t) } if (set.env) return; const { g, head, P } = set; if (head.people.length) g.add(this.people(head.people))
    const p = new THREE.PMREMGenerator(this.v.r), sc = new THREE.Scene(), keep = g.children.slice(); sc.add(...keep.filter((o) => o !== set.pool && o !== set.rain && o !== set.shade)); set.env = p.fromScene(sc, .03, .1, 400, { size: 128, position: new THREE.Vector3(0, (P.water || 0) + 1.3, 1) }).texture; p.dispose(); g.add(...keep)
  }
  // brown flood with rings of rain, or a thin mirror over a polished floor or wet road
  pool(P) {
    const w = !!P.water, u = { tR: { value: this.rt.texture }, uM: { value: this.M }, t: this.T, uHaze: { value: new THREE.Vector4(...P.haze) }, uWho: { value: new THREE.Vector4(0, 0, 99, 99) }, uF: { value: new THREE.Vector2(...(P.floor || [0, 0])) } }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w ? 30 : 60, w ? 80 : 16, 1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: !w, depthWrite: w, uniforms: u, vertexShader: 'uniform mat4 uM;varying vec4 vM;varying vec3 vW,vL;void main(){vL=position;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vM=uM*w;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: `uniform sampler2D tR;uniform float t;uniform vec4 uWho;uniform vec2 uF;varying vec4 vM;varying vec3 vW,vL;${HAZE}
      float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
      float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
      float fb(vec2 p){return n2(p)*.5+n2(p*2.1+7.)*.27+n2(p*4.3+3.)*.15+n2(p*9.1)*.08;}
      float hgt(vec2 p){float k=fb(p*.9+vec2(t*.16,t*.3))*.085+fb(p*2.7-vec2(t*.3,-t*.5))*.028;for(int i=0;i<2;i++){vec2 q=i<1?uWho.xy:uWho.zw;float d=length(p-q);k+=sin(d*13.-t*5.)*.011*exp(-d*1.5)*smoothstep(.15,.4,d);}return k;}
      vec2 rain(vec2 p){vec2 s=vec2(0.);for(int L=0;L<3;L++){vec2 q=p*(2.3+float(L)*1.1)+float(L)*17.3,c=floor(q);float ph=h1(c+float(L)*3.1),a=fract(t*1.3+ph),n=floor(t*1.3+ph);vec2 o=vec2(h1(c+n*1.7),h1(c*1.3+n+5.))*.5+.25,d=fract(q)-o;float r=length(d),e=r-a*.27;s+=d/max(r,1e-3)*sin(e*60.)*exp(-e*e*900.)*(1.-a);}return s;}
      void main(){vec2 p=vL.xz;vec3 v=normalize(cameraPosition-vW);float D=distance(cameraPosition,vW);` + (w ? `
        float e=.02+D*.004;vec2 g=vec2(hgt(p+vec2(e,0.))-hgt(p-vec2(e,0.)),hgt(p+vec2(0.,e))-hgt(p-vec2(0.,e)))/(2.*e);g+=rain(p)*.3*smoothstep(16.,3.,D);vec3 n=normalize(vec3(-g.x,1.,-g.y));
        vec2 uv=vM.xy/vM.w*.5+.5+n.xz*vec2(.09,.16);vec3 r=texture2D(tR,clamp(uv,.002,.998)).rgb;float c=max(dot(n,v),0.),f=.035+.82*pow(1.-c,4.2);float silt=fb(p*.55+vec2(t*.05,t*.1)+fb(p*1.3)*.8);vec3 mud=mix(vec3(.105,.066,.032),vec3(.2,.135,.07),smoothstep(.3,.72,silt));mud*=.8+.5*clamp(n.x*.6+n.z*.5+.45,0.,1.);
        float scum=smoothstep(.6,.72,fb(vec2(p.x*2.2,p.y*.7)+vec2(0.,t*.12)))*smoothstep(.45,.6,n2(p*9.+t*.1));mud=mix(mud,vec3(.34,.29,.21),scum*.45);for(int i=0;i<2;i++){vec2 q=i<1?uWho.xy:uWho.zw;mud*=1.-.45*exp(-pow(length(p-q)/.42,2.));}
        gl_FragColor=vec4(haze(mix(mud,r,f),vW),1.);` : `
        float wet=uF.y>.5?smoothstep(.5,.62,fb(p*.42+3.)):.55+.25*n2(p*1.7);vec2 w=(vec2(n2(p*7.),n2(p*7.+9.))-.5)*(uF.y>.5?.012:.004);vec3 r=texture2D(tR,clamp(vM.xy/vM.w*.5+.5+w,.002,.998)).rgb;if(uF.y<.5){r=vec3(0.);for(int i=-5;i<=5;i++)r+=min(texture2D(tR,clamp(vM.xy/vM.w*.5+.5+w+vec2(float(i)*.0012,float(i)*.007),.002,.998)).rgb,vec3(1.5))/11.;}
        float f=.05+.95*pow(1.-max(v.y,0.),3.2);gl_FragColor=vec4(r,clamp(f*wet*(uF.y>.5?.85:uF.x*1.6),0.,.9));`) + '}' }))
    m.position.set(0, P.water || .012, w ? -20 : 2); m.frustumCulled = false; m.renderOrder = 0; return m
  }
  rain() {
    const n = this.low ? 500 : 1400, p = new Float32Array(n * 6), a = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const x = Math.random() * 14 - 7, y = Math.random() * 9, z = Math.random() * 16; p.set([x, y, z, x, y, z], i * 6); a[i * 2 + 1] = 1 }
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)).setAttribute('end', new THREE.BufferAttribute(a, 1)), c = new THREE.Vector3(), m = new THREE.LineSegments(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: this.T, c: { value: c } }, vertexShader: 'attribute float end;uniform float t;uniform vec3 c;varying float a;void main(){vec3 p=position;p.y=mod(p.y-t*(9.+mod(position.x*7.,2.)),9.)+end*.34-.5;p.x+=end*.035;p.x=c.x+p.x;p.z=c.z-p.z+.3;p.y+=1.;vec4 q=viewMatrix*vec4(p,1.);a=smoothstep(.5,1.6,-q.z)*smoothstep(17.,6.,-q.z)*(.35+.65*end);gl_Position=projectionMatrix*q;}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(.72,.78,.82,a*.3);}' })); m.frustumCulled = false; m.renderOrder = 5; m.eye = c; return m
  }
  // standing people: the bodies of the gallery once more. list: [x, y, z, direction]
  people(list) {
    if (this.low && list.length > 60) list = list.filter((_, i) => i % 2)
    const g = new THREE.Group(), K = this.v.crowd.group.children, q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), V = (...a) => new THREE.Vector3(...a)
    K.forEach((k, i) => { const l = list.filter((_, j) => (j * 7 + (j / 10 | 0)) % K.length === i); if (!l.length) return; const I = new THREE.InstancedMesh(k.geometry, k.material, l.length); l.forEach(([x, y, z, h], j) => { const f = .95 + (x * 7.3 + z * 3.1 - Math.floor(x * 7.3 + z * 3.1)) * .1; I.setMatrixAt(j, M.compose(V(x, y, z), q.setFromAxisAngle(up, h), V(f, f, f))) }); I.frustumCulled = false; I.castShadow = !this.low; g.add(I) }); return g
  }
  show(name, x, parent) {
    if (this.now && this.now.name !== name) this.hide(true); const s = this.get(name); if (!s) return null; if (this.now === s) return s; this.warm(name); this.now = s; s.g.visible = true; s.g.position.set(x, 0, 0); parent.add(s.g); this.old ||= this.v.scene.environment; this.v.scene.environment = s.env; this.v.scene.environmentIntensity = s.P.env; const f = this.v.scene.fog; this.fog ||= { c: f.color.clone(), d: f.density }; f.color.setRGB(...s.P.haze.slice(0, 3)); f.density = Math.sqrt(s.P.haze[3]) * .12; return s
  }
  hide(keep = false) { const s = this.now; if (!s) return; s.g.visible = false; this.now = null; this.v.scene.environment = this.old; this.v.scene.environmentIntensity = 1; this.v.scene.fog.color.copy(this.fog.c); this.v.scene.fog.density = this.fog.d; if (!keep) for (const a of Object.values(this.all)) for (const k of a.set?.g.children || []) k.material?.uniforms?.tM?.value.dispose() }                        // the picture leaves the graphics memory, the file stays loaded
  tick(t, cam) {
    const s = this.now; if (!s) return; this.T.value = t; const c = this.v.crowd.U; c.t.value = t
    for (const [i, f] of Object.values(s.floats).entries()) { f.position.set(f.home.x + Math.sin(t * .23 + i * 2) * .1, f.home.y + Math.sin(t * 1.3 + i * 1.7) * .022, f.home.z + t * .035 % 1.2); f.rotation.set(Math.sin(t * 1.1 + i) * .06, Math.sin(t * .2 + i * 3) * .3, Math.sin(t * 1.25 + i * 2.1) * .07) }
    if (s.rain) s.rain.eye.set(cam.position.x, 0, cam.position.z); cam.updateMatrixWorld(); s.dome.position.copy(s.g.worldToLocal(cam.position.clone())); c.hype.value = s.cheer || 0
  }
  // the scene once more from below the surface
  reflect(c) {
    const s = this.now; if (!s?.pool) return; const r = this.v.r, k = this.cam, h = s.pool.getWorldPosition(new THREE.Vector3()).y, m = new THREE.Matrix4(), flip = new THREE.Matrix4().makeTranslation(0, 2 * h, 0).multiply(m.makeScale(1, -1, 1)); c.updateMatrixWorld(); k.matrixWorld.multiplyMatrices(flip, c.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); k.matrixWorldInverse.copy(k.matrixWorld).invert(); k.projectionMatrix.copy(c.projectionMatrix)
    const P = k.projectionMatrix, pl = new THREE.Vector4(0, 1, 0, -h - .005).applyMatrix4(new THREE.Matrix4().copy(k.matrixWorld).transpose()), q = new THREE.Vector4((Math.sign(pl.x) + P.elements[8]) / P.elements[0], (Math.sign(pl.y) + P.elements[9]) / P.elements[5], -1, (1 + P.elements[10]) / P.elements[14]); pl.multiplyScalar(2 / pl.dot(q)); P.elements[2] = pl.x; P.elements[6] = pl.y; P.elements[10] = pl.z + 1; P.elements[14] = pl.w; k.projectionMatrixInverse.copy(P).invert()
    this.M.multiplyMatrices(new THREE.Matrix4().multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse), new THREE.Matrix4())
    const hide = [s.pool, s.rain, s.shade, this.v.dust.m, ...this.v.greg.furs].filter((o) => o?.visible), sh = r.shadowMap.autoUpdate; hide.forEach((o) => { o.visible = false }); r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.clear(); r.render(this.v.scene, k); r.shadowMap.autoUpdate = sh; hide.forEach((o) => { o.visible = true })
  }
}
