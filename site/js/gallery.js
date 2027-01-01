// THE GALLERY: working people on three balconies. Every person is a still body with two poses, leaning on the rail and cheering; the picture card blends them. 80 people, 10 draws.
import * as THREE from 'three'
import { Body, MAN, pose } from './body.js'
const LEAN = { y: 1.3, pitch: .22, hands: [.24, 1.02, .42], nod: .25, feet: [.13, .09, -.05] }, CHEER = [{ hands: [.34, 1.85, .12], y: 1.37 }, { hl: [.3, 1.05, .35], hr: [-.3, 1.9, .2], y: 1.37 }, { hands: [.08, 1.35, .4], y: 1.37 }]
const SHIRTS = [[.2, .34, .58], [.62, .17, .13], [.78, .6, .2], [.16, .4, .33], [.7, .7, .68], [.85, .42, .12], [.28, .3, .36], [.44, .56, .7], [.5, .3, .2], [.35, .5, .3]]
export function gallery(view) {
  const U = { t: { value: 0 }, hype: { value: 0 } }, group = new THREE.Group(), seats = []; let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647
  for (const side of [-1, 1]) { for (let z = -10.9; z < 7.3; z += .78 + rnd() * .3) seats.push([side * (10.28 + rnd() * .1), z, -side * Math.PI / 2 + (rnd() - .5) * .5]); for (let z = -10; z < 7; z += 1.3 + rnd() * .5) seats.push([side * (11.05 + rnd() * .15), z, -side * Math.PI / 2 + (rnd() - .5) * .5]) }
  for (let x = -8.6; x < 8.8; x += .95 + rnd() * .35) seats.push([x, -9.72 - rnd() * .1, (rnd() - .5) * .5])
  const kinds = SHIRTS.map((rgb, i) => {
    const model = ['Patron', 'Veteran', 'Heir', 'Fixer', 'Enforcer'][i % 5], rig = view.man(model, 0, rgb, true), mesh = rig.mesh, n = mesh.geometry.attributes.position.count, v = new THREE.Vector3(); view.scene.remove(rig.root)
    const bake = (o) => { const b = new Body(MAN); b.now.set(pose(MAN, o)); b.snap(); rig.draw(b); mesh.skeleton.update(); const a = new Float32Array(n * 3); for (let k = 0; k < n; k++) { mesh.getVertexPosition(k, v); v.toArray(a, k * 3) } return a }
    const g = new THREE.BufferGeometry(); g.setIndex(mesh.geometry.index); g.setAttribute('position', new THREE.BufferAttribute(bake(LEAN), 3)); g.setAttribute('up2', new THREE.BufferAttribute(bake(CHEER[i % 3]), 3)); for (const k of Object.keys(mesh.geometry.attributes)) if (/^uv/.test(k)) g.setAttribute(k, mesh.geometry.attributes[k]); g.computeVertexNormals()
    const m = new THREE.MeshStandardMaterial({ map: mesh.material.map, roughness: .85, envMapIntensity: .75, side: THREE.DoubleSide })
    m.onBeforeCompile = (q) => { q.uniforms.uT = U.t; q.uniforms.uH = U.hype; q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 up2;uniform float uT,uH;').replace('#include <begin_vertex>', `float ph=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*437.5)*6.283;float ch=smoothstep(.15+ph*.07,.4+ph*.07,uH);vec3 transformed=mix(position,up2,ch);float hi=smoothstep(.6,1.5,position.y);
      transformed.x+=sin(uT*.8+ph)*.035*hi;transformed.z+=sin(uT*.6+ph*2.)*.03*hi;transformed.y+=abs(sin(uT*7.+ph))*.1*ch;`) }
    return { g, m, at: [] }
  })
  seats.forEach((p, i) => kinds[(i * 7 + (i / 10 | 0)) % 10].at.push(p)); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0)
  for (const k of kinds) { const I = new THREE.InstancedMesh(k.g, k.m, k.at.length); k.at.forEach(([x, z, h], i) => { const f = .96 + rnd() * .09; I.setMatrixAt(i, M.compose(new THREE.Vector3(x, 5.28, z), q.setFromAxisAngle(up, h), new THREE.Vector3(f, f, f))) }); I.frustumCulled = false; group.add(I) }
  group.count = seats.length; return { group, U, cheer(n) { U.hype.value = Math.min(1, U.hype.value + n) }, draw(dt, t) { U.t.value = t; U.hype.value *= Math.exp(-.55 * dt) } }
}
// two flags of the fictional Republika ng Saging beside the seal. Cloth is the lower two thirds of the picture, it moves in the draught of the air conditioner
export function flags(src, view) {
  let m = null; src.traverse((o) => { if (o.isMesh) m = o }); const g = new THREE.Group(), mat = m.material; mat.envMapIntensity = .8; mat.side = THREE.DoubleSide
  mat.onBeforeCompile = (s) => { s.uniforms.uT = view.beamU.t; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat cl=step(.336,uv.y)*smoothstep(2.2,.7,position.y)*smoothstep(.01,.12,length(position.xz));float ph=uT*1.25+position.y*3.1+modelMatrix[3].x;transformed.x+=sin(ph)*.018*cl;transformed.z+=cos(ph*.83)*.022*cl;') }
  for (const s of [-1, 1]) { const k = new THREE.Mesh(m.geometry, mat); k.position.set(s * 3.2, .88, 6.35); k.scale.setScalar(1.9); k.rotation.y = Math.PI + s * .35; k.castShadow = k.receiveShadow = true; g.add(k) } return g
}
