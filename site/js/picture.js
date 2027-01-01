// THE PICTURE. The scene goes into a buffer with real light values and depth. Then: contact shade from the depth (SSAO), glow of what is brighter than white (bloom, three sizes),
// film curve (AgX), grade, vignette, grain. share = part of the screen pixels, rich = contact shade and glow on or off: the two brakes for slow machines.
import * as THREE from 'three'
const VS = 'out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}'
const pass = (u, f) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: u, vertexShader: VS, fragmentShader: 'precision highp float;in vec2 vU;out vec4 o;' + f })
export const LOOK = { ao: .38, aoPower: 1.5, bloom: .55, threshold: 1.15, exposure: 1.42, contrast: 1.07, saturation: .9, vignette: .62, sharp: .45 }
export class Picture {
  constructor(renderer, scene, camera, light = false) {
    this.light = light; this.r = renderer; this.scene = scene; this.camera = camera; this.share = 1; this.rich = !light; this.before = null
    renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.setPixelRatio(1)
    const T = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, ...o }); this.buffer = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.UnsignedIntType) })
    this.ao = T({ type: THREE.UnsignedByteType }); this.ao2 = T({ type: THREE.UnsignedByteType }); this.glow = [T(), T(), T()]; this.glow2 = [T(), T(), T()]; const V = () => ({ value: new THREE.Vector2() }), C = { value: this.buffer.texture }, D = { value: this.buffer.depthTexture }
    this.mAO = pass({ tD: D, uP: { value: new THREE.Matrix4() }, uI: { value: new THREE.Matrix4() }, uPx: V(), uR: { value: LOOK.ao }, uK: { value: LOOK.aoPower } }, `uniform sampler2D tD;uniform mat4 uP,uI;uniform vec2 uPx;uniform float uR,uK;
      vec3 at(vec2 u){vec4 p=uI*vec4(vec3(u,texture(tD,u).r)*2.-1.,1.);return p.xyz/p.w;}
      void main(){vec3 p=at(vU);if(-p.z>26.){o=vec4(1.);return;}vec3 a=at(vU+vec2(uPx.x,0.))-p,b=p-at(vU-vec2(uPx.x,0.)),c=at(vU+vec2(0.,uPx.y))-p,d=p-at(vU-vec2(0.,uPx.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
        float r0=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831,s=0.;float R=uR*uP[1][1]*.5/-p.z;float asp=uP[0][0]/uP[1][1];
        for(int i=0;i<12;i++){float k=(float(i)+.5)/12.,g=r0+float(i)*2.39996;vec3 v=at(vU+vec2(cos(g)*asp,sin(g))*R*sqrt(k))-p;float l=dot(v,v);s+=max(0.,dot(v,n)-.012*(1.-p.z*.12))/(l+.006)*max(0.,1.-l/(uR*uR))*sqrt(l);}
        o=vec4(vec3(pow(clamp(1.-s/12.*2.3,0.,1.),uK)),1.);}`)
    this.mBlur = pass({ tC: { value: null }, tD: D, uD: V(), uN: { value: new THREE.Vector2(.08, 90) } }, `uniform sampler2D tC,tD;uniform vec2 uD,uN;float z(vec2 u){float d=texture(tD,u).r;return uN.x*uN.y/(uN.y-d*(uN.y-uN.x));}
      void main(){float c=z(vU),s=0.,w=0.;for(int i=-3;i<=3;i++){vec2 u=vU+uD*float(i);float k=exp(-float(i*i)*.16)*max(.0,1.-abs(z(u)-c)*5.);s+=texture(tC,u).r*k;w+=k;}o=vec4(vec3(s/max(w,1e-3)),1.);}`)
    this.mCut = pass({ tC: C, uPx: V(), uT: { value: LOOK.threshold } }, `uniform sampler2D tC;uniform vec2 uPx;uniform float uT;vec3 f(vec2 u){vec3 c=texture(tC,u).rgb;if(!(c.r<1e3&&c.g<1e3&&c.b<1e3))return vec3(0.);c=clamp(c,0.,9.);float l=max(c.r,max(c.g,c.b));return c*max(0.,l-uT)/max(l,1e-4);}void main(){o=vec4((f(vU+uPx)+f(vU-uPx)+f(vU+uPx*vec2(1.,-1.))+f(vU+uPx*vec2(-1.,1.)))*.25,1.);}`)
    this.mSoft = pass({ tC: { value: null }, uD: V() }, 'uniform sampler2D tC;uniform vec2 uD;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-5;i<=5;i++){float k=exp(-float(i*i)*.09);s+=texture(tC,vU+uD*float(i)).rgb*k;w+=k;}o=vec4(s/w,1.);}')
    this.mat = pass({ tC: C, tA: { value: this.ao.texture }, g0: { value: this.glow[0].texture }, g1: { value: this.glow[1].texture }, g2: { value: this.glow[2].texture }, uPx: V(), uSharp: { value: LOOK.sharp }, uTime: { value: 0 }, uE: { value: LOOK.exposure }, uB: { value: LOOK.bloom }, uRich: { value: 1 }, uG: { value: new THREE.Vector3(LOOK.contrast, LOOK.saturation, LOOK.vignette) } }, `
      uniform sampler2D tC,tA,g0,g1,g2;uniform vec2 uPx;uniform vec3 uG;uniform float uSharp,uTime,uE,uB,uRich;
      vec3 agx(vec3 v){v=mat3(.842479,.0423283,.0423757,.0784336,.878469,.0784336,.0792237,.0791661,.879143)*v;v=(clamp(log2(max(v,1e-6)),-12.47393,4.026069)+12.47393)/16.5;vec3 a=v*v,b=a*a;v=15.5*b*a-40.14*b*v+31.96*b-6.868*a*v+.4298*a+.1191*v-.00232;v=pow(max(v,0.),vec3(1.32));return mat3(1.19688,-.0528969,-.0529716,-.0980209,1.1519,-.0980435,-.0990297,-.0989612,1.15107)*v;}
      void main(){vec3 c=texture(tC,vU).rgb,n=(texture(tC,vU+vec2(uPx.x,0)).rgb+texture(tC,vU-vec2(uPx.x,0)).rgb+texture(tC,vU+vec2(0,uPx.y)).rgb+texture(tC,vU-vec2(0,uPx.y)).rgb)*.25;
        c=max(c+clamp((c-n)*uSharp,-.14*c,.35*c+.02),0.);float l=max(c.r,max(c.g,c.b));if(uRich>.5){c*=mix(texture(tA,vU).r,1.,smoothstep(.7,1.6,l));c+=(texture(g0,vU).rgb*.5+texture(g1,vU).rgb*.32+texture(g2,vU).rgb*.24)*uB;}
        vec2 q=vU-.5;c=agx(c*uE*(1.-dot(q,q)*uG.z));float y=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(y),c,uG.y);c=(c-.42)*uG.x+.42;c*=mix(vec3(.93,1.,1.035),vec3(1.035,1.,.93),smoothstep(.12,.7,y));
        c+=(fract(sin(dot(gl_FragCoord.xy+uTime,vec2(12.9898,78.233)))*43758.5453)-.5)*.018;o=vec4(clamp(c,0.,1.),1.);}`)
    this.tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)), this.mat); this.tri.frustumCulled = false; this.one = new THREE.Scene().add(this.tri); this.flat = new THREE.Camera()
  }
  size(share = this.share) {
    this.share = share; const dpr = Math.min(devicePixelRatio || 1, this.light ? 2 : 1.5), w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr), a = Math.max(8, Math.round(w * share)), b = Math.max(8, Math.round(h * share)), U = (m, k, x, y) => m.uniforms[k].value.set(x, y)
    this.r.setSize(w, h, false); this.buffer.setSize(a, b); U(this.mat, 'uPx', 1 / a, 1 / b); this.ao.setSize(a >> 1, b >> 1); this.ao2.setSize(a >> 1, b >> 1); U(this.mAO, 'uPx', 1 / a, 1 / b); U(this.mCut, 'uPx', 1 / a, 1 / b); [4, 8, 16].forEach((k, i) => { this.glow[i].setSize(Math.ceil(a / k), Math.ceil(b / k)); this.glow2[i].setSize(Math.ceil(a / k), Math.ceil(b / k)) }); this.camera.aspect = innerWidth / innerHeight; this.camera.updateProjectionMatrix()
  }
  go(m, to) { this.tri.material = m; this.r.setRenderTarget(to); this.r.render(this.one, this.flat) }
  draw() {
    const r = this.r, c = this.camera; this.before?.(); r.setRenderTarget(this.buffer); r.render(this.scene, c); this.mat.uniforms.uRich.value = this.rich ? 1 : 0
    if (this.rich) {
      const B = this.mBlur.uniforms, S = this.mSoft.uniforms, w = this.ao.width, h = this.ao.height; this.mAO.uniforms.uP.value.copy(c.projectionMatrix); this.mAO.uniforms.uI.value.copy(c.projectionMatrixInverse); B.uN.value.set(c.near, c.far); this.go(this.mAO, this.ao); B.tC.value = this.ao.texture; B.uD.value.set(1 / w, 0); this.go(this.mBlur, this.ao2); B.tC.value = this.ao2.texture; B.uD.value.set(0, 1 / h); this.go(this.mBlur, this.ao)
      this.glow.forEach((g, i) => { if (i) { S.tC.value = this.glow[i - 1].texture; S.uD.value.set(0, 0); this.go(this.mSoft, g) } else this.go(this.mCut, g); S.tC.value = g.texture; S.uD.value.set(1 / g.width, 0); this.go(this.mSoft, this.glow2[i]); S.tC.value = this.glow2[i].texture; S.uD.value.set(0, 1 / g.height); this.go(this.mSoft, g) })
    }
    this.mat.uniforms.uTime.value = performance.now() % 1000; this.go(this.mat, null)
  }
}
