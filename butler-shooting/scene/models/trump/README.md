# Donald Trump figure (RenderHub, 3designer94, bought by Sam for editorial use)

Source: /mnt/project-files/FBX_BLENDER.rar -> Donald_Trump.Fbx (Character Creator 4 export). Six minor texture maps in the rar were cut short (upper-teeth AO, arm SSS, head CFULC mask, leg roughness, tongue AO, jacket roughness); nothing else is missing.

Files here:
- trump_full.glb (131 MB): assimp `export Donald_Trump.Fbx trump.glb -fglb2`, every mesh, morph target and texture embedded.
- trump_slim.glb (9.4 MB): slim.mjs (gltf-transform 3.10.1 + sharp) dropped morph targets, animations, extra maps and some primitives, and resized textures to 1024. This is what the web pages load (as base64 trump.glb.txt in scene/page/).

Frame and scale as exported: units are centimetres, z up, facing +y? check in your loader; in three.js the opening page wraps gl.scene in a group rotated x = -90 deg, then scales the whole figure to 1.90 m tall (bounding box). Bones are joints found by name, not skinned bones: CC_Base_NeckTwist01, CC_Base_Head, CC_Base_L/R_Upperarm, _Forearm, _Hand.
Head materials (by name): Skin_Head, Eye, Cornea, Brow, Eyelash, Hair, Scalp. Hidden in the pages: legs, Scalp_Transparency, Hair_Transparency, FS_Tie, the 'Slick*' hairstyle meshes.
Posing code (porion lock to the head position, turn split 40% neck / 60% head, two-bone arm IK, cap): poseTrump() in scene/page/grounds.js. The porion is taken from the head mesh's ear extremes, 0.125 m below the top of the head.
