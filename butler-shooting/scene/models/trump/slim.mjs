import { NodeIO } from '@gltf-transform/core';
import { prune, dedup, textureCompress, weld } from '@gltf-transform/functions';
import sharp from 'sharp';
const [, , src, out] = process.argv;
const io = new NodeIO(); const doc = await io.read(src); const root = doc.getRoot();
const DROP = /Tongue|Teeth|EyeOcclusion|TearLine|Male_Brow_Base|Nails|Leg|Pants|Shoes/;   // parts never seen at the podium (legs hidden by the lectern; pants kept below)
for (const a of root.listAnimations()) a.dispose();
for (const mesh of root.listMeshes()) for (const p of mesh.listPrimitives()) {
  for (const t of p.listTargets()) t.dispose();
  const mat = p.getMaterial(); const n = mat ? mat.getName() : '';
  if (/Tongue|Teeth|Eye_Occlusion|Tearline|Brow_Base|Scalp_Transparency_Transparency/.test(n)) { p.dispose(); continue; }
  if (mat) { mat.setMetallicFactor(0); mat.setOcclusionTexture(null); mat.setMetallicRoughnessTexture(null); mat.setEmissiveTexture(null);
    if (!/Skin_Head|Jacket|Shirt/.test(n)) mat.setNormalTexture(null); }
}
for (const mesh of root.listMeshes()) mesh.setWeights([]);
await doc.transform(prune(), dedup(), textureCompress({ encoder: sharp, targetFormat: undefined, resize: [1024, 1024], quality: 82 }));
await io.write(out, doc);
