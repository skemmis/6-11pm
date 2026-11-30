// Builds the web cap: one material with the painted colour, the normal and roughness maps; geometry welded and quantised.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune, dedup, weld, quantize } from '@gltf-transform/functions';
import fs from 'fs';
const [,, inp, dir, out] = process.argv;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(inp); const root = doc.getRoot();
for (const t of root.listTextures()) t.dispose();
const mk = (f, mime) => doc.createTexture(f).setImage(fs.readFileSync(`${dir}/${f}`)).setMimeType(mime);
const col = mk('cap_color.jpg', 'image/jpeg'), nor = mk('cap_normal.jpg', 'image/jpeg'), rgh = mk('cap_rough.jpg', 'image/jpeg');
const mat = doc.createMaterial('cap').setBaseColorTexture(col).setNormalTexture(nor).setRoughnessFactor(1).setMetallicFactor(0);
for (const m of root.listMeshes()) for (const p of m.listPrimitives()) p.setMaterial(mat);
for (const m of root.listMaterials()) if (m !== mat) m.dispose();
await doc.transform(dedup(), weld(), quantize(), prune());
await io.write(out, doc);
console.log(fs.statSync(out).size);
