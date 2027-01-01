// node pack.mjs    out/*.glb, light and tiles -> site/assets, small. Needs gltf-transform and sharp (npm i in this folder).
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { PropertyType } from '@gltf-transform/core'
import { dedup, prune, quantize, textureCompress, weld } from '@gltf-transform/functions'
import sharp from 'sharp'
import fs from 'node:fs'
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), out = '../site/assets/models'
await Promise.all(['greg', 'speaker', 'hall', 'flag', 'patron', 'veteran', 'heir', 'fixer', 'enforcer'].map(async (f) => {
  const d = await io.read(`out/${f}.glb`); for (const n of d.getRoot().listNodes()) if (n.getName().startsWith('Plane')) n.dispose()
  const keep = f === 'hall'
  await d.transform(weld(), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.MESH, PropertyType.TEXTURE] }), prune({ keepAttributes: keep, keepLeaves: true }), textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 82, resize: [1024, 1024] }), quantize({ pattern: /^(NORMAL|TEXCOORD_1|WEIGHTS_0)$/, quantizeTexcoord: 16 }))
  const u = await io.writeBinary(d); fs.writeFileSync(`${out}/${f}.glb`, u); console.log(f, (u.length / 1024) | 0, 'kB')
}))
