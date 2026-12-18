// Remove stored normals so that identical vertices can be merged (weld) and the mesh can be simplified.
// Used for scans whose shading is already baked into the texture (three.js then uses flat shading).
// Usage: node strip_normals.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld } from '@gltf-transform/functions';
const [,, inp, out] = process.argv;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(inp);
for (const mesh of doc.getRoot().listMeshes())
  for (const prim of mesh.listPrimitives()) prim.setAttribute('NORMAL', null);
await doc.transform(weld());
await io.write(out, doc);
console.log('ok', out);
