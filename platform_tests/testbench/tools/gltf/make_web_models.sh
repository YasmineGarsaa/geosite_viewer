#!/bin/sh
# Make the three web versions of one geosite model (run from this folder, in Git Bash or WSL):
#   full    public/models/<id>.glb          computers: full geometry, 4096 px textures
#   mobile  public/models/mobile/<id>.glb   phones and tablets: half the triangles, 2048 px textures
#   preview public/models/preview/<id>.glb  shown first everywhere: 10 % of the triangles, 1024 px textures
# Usage: sh make_web_models.sh <id> [--no-normals]
#   --no-normals  removes stored normals first, so that the mesh can be merged and simplified.
#                 Use it for scans whose triangles are all separate (the file barely shrinks otherwise);
#                 lighting then comes from the texture (three.js uses flat shading). Check the result visually.
set -e
id=$1
src=../../models/geosites/$id.glb
pub=../../../../public/models
web=../../models/geosites_web/$id.glb
mkdir -p $pub/mobile $pub/preview ../../models/geosites_web
if [ "$2" = "--no-normals" ]; then
  node strip_normals.mjs $src ../../models/geosites_web/${id}_prep.glb
  src=../../models/geosites_web/${id}_prep.glb
fi
npx gltf-transform optimize $src $web --compress meshopt --texture-compress webp --texture-size 4096 --simplify false
cp $web $pub/$id.glb
npx gltf-transform optimize $src $pub/mobile/$id.glb --compress meshopt --texture-compress webp --texture-size 2048 --simplify true --simplify-ratio 0.5 --simplify-error 0.001
npx gltf-transform optimize $src $pub/preview/$id.glb --compress meshopt --texture-compress webp --texture-size 1024 --simplify true --simplify-ratio 0.1 --simplify-error 0.002
rm -f ../../models/geosites_web/${id}_prep.glb
ls -l $pub/$id.glb $pub/mobile/$id.glb $pub/preview/$id.glb
