# How to add a geosite

This guide adds one new site to the Geosite Viewer, from finding a 3D model to publishing it online.
It takes about 1–2 hours per site, most of it for the texts and the annotation points.

In the examples the new site is called `my_site`. Use a short id with lower-case letters, numbers and `_` only
(for example `szarvaskő_pillow` is wrong, `szarvasko_pillow` is right). Commands are for PowerShell on Windows
(`npm.cmd` / `npx.cmd`); on Mac or Linux leave out the `.cmd`.

## Overview

| Step | What | Where |
|---|---|---|
| 1 | Find a model with a free licence and download it | Sketchfab (or another source) |
| 2 | Compress the model for the web | `platform_tests/testbench/tools/gltf` |
| 3 | Make the small preview model | same |
| 4 | Check the model in the app | "Your model" page |
| 5 | Write the site entry (texts, geology, credit) | `make_site_json.py` |
| 6 | Place the annotation points and choose the starting view | `threejs.html?place=1` |
| 7 | Add photos (optional) | `photos.json` |
| 8 | Generate the site files and the thumbnail | `make_site_json.py`, `tools/thumbnails.html` |
| 9 | Check, add sources to Zotero, publish | `npm.cmd run dev`, `git push` |

## 1. Find and download a model

A model can be used when **all** of these are true:

- **Licence:** CC BY or CC0 (CC BY-SA is also fine, but the app must then say so). Not "Standard" or "Editorial" Sketchfab licences.
- **Download allowed:** the "Download 3D model" button is active.
- **It is really a geosite:** an outcrop, cave, landform or rock, not a building or a drone survey of a village.
- **Real scale (preferred):** most phone-LiDAR and photogrammetry models are in metres. Without real scale the
  site still works, but measuring is switched off.
- **Size:** the original download should be under about 100 MB.

Download the **glTF binary (.glb)** version (on Sketchfab: "glTF", which gives a .glb inside a .zip, or ".glb")
and save it as:

```
platform_tests/testbench/models/geosites/my_site.glb
```

Write down the Sketchfab model id (the long code at the end of the model's address), the author and the licence.

## 2. Compress the model

In PowerShell:

```
cd platform_tests/testbench/tools/gltf
npx.cmd gltf-transform optimize ../../models/geosites/my_site.glb ../../models/geosites_web/my_site.glb --compress meshopt --texture-compress webp --texture-size 4096 --simplify false
copy ../../models/geosites_web/my_site.glb ../../../../public/models/
```

This keeps the full shape and makes the file 70–85 % smaller. The result should be under about 15 MB;
if it is larger, try `--texture-size 2048`.

## 3. Make the preview model

```
npx.cmd gltf-transform optimize ../../models/geosites/my_site.glb ../../../../public/models/preview/my_site.glb --compress meshopt --texture-compress webp --texture-size 1024 --simplify true --simplify-ratio 0.1 --simplify-error 0.002
```

The preview is shown first while the full model loads. If it is not clearly smaller (under 40 % of the full model),
the app simply does not use it; that happened with Kis-Gerecse.

## 4. Check the model in the app

```
cd ../../../..
npm.cmd run dev
```

Open http://127.0.0.1:5173/#/open ("Your model") and drop `public/models/my_site.glb` on the page. Check:

- **Does it look right?** Textures present, nothing missing, the right way up.
- **Size:** the "Size" line should match the real site (for example a 14 m rock shows about 14–25 units,
  because the scan usually includes some ground around it). If it is far off (0.02 units for a 3 m rock),
  the model has no real scale: add the id to `UNSCALED` in step 5.
- **Measure** a known feature after ticking "The model is in metres".

## 5. Write the site entry

Open `platform_tests/testbench/tools/make_site_json.py`, copy one complete `dict(...)` block in the `SITES` list
(for example Teufelstisch) and change every value:

- `id`, `name`, `name_local`, `country`, `region`
- `location`: `lat`, `lon` (check them in OpenStreetMap) and a short `note` saying what the pin shows
- `protection`: protected area, geopark, UNESCO status
- `site_type`, `geology` (`rock`, `age`, `process`)
- `text_public` (2–3 sentences for visitors) and `text_student` (more technical)
- `annotations`: three points, each `("front", "Short title", "One or two sentences.")`. The first word is only a
  rough starting position; the exact points are placed in step 6.
- `model`: `sketchfab_uid` and `method` (for example "Photogrammetry")
- `credit`: author, source address and licence (`CC_BY` for CC BY 4.0)
- `sources`: addresses of the facts you used. Add every source to Zotero as well.

Then add the id to the small tables below `SITES`:

- `VIEWS`: the starting view, `(azimuth, elevation)` in degrees; start with `(0, 10)` and adjust in step 6
- `GROUPS`: rock group and era for the catalogue filters (use the existing names where possible)
- `UNSCALED`: only if the model has no real scale

A new country also needs a short code in `src/components/ui.js` (`COUNTRY`), for example `Austria: 'AT'`.
To keep a site out of the catalogue for now, add `reserve=True` to its block.

## 6. Place the annotation points and the starting view

From the `project` folder, start the test server:

```
python platform_tests/testbench/tools/range_server.py 8766 .
```

Open http://127.0.0.1:8766/platform_tests/testbench/threejs.html?model=geo:my_site&rotate=0&place=1

- Turn the model and click the exact spot of each feature. The coordinates appear at the top
  (`clicked: [x, y, z]`) and a numbered label stays on the model.
- Copy the three points into `MANUAL` in `make_site_json.py`:
  `"my_site": {1: [x, y, z], 2: [...], 3: [...]},`
- If a point is your own interpretation, add it to `UNCERTAIN`, so it is flagged for a geologist.
- Note from which side the model looks best and set `VIEWS` (azimuth 0 = front, 90 = right side,
  180 = back; elevation = how far from above).

## 7. Photos (optional)

Look for the site on Wikimedia Commons. Use only photos with a free licence (CC0, CC BY, CC BY-SA).
Save a version about 960 px wide as `public/photos/my_site_1.jpg` and add an entry to
`platform_tests/testbench/tools/photos.json`:

```json
"my_site": [
  { "file": "photos/my_site_1.jpg", "caption": "What the photo shows", "author": "Photographer",
    "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "source": "https://commons.wikimedia.org/wiki/File:..." }
]
```

Add the photo to Zotero too.

## 8. Generate the site files and the thumbnail

```
python platform_tests/testbench/tools/make_site_json.py
```

This writes `public/data/sites/my_site.json` and updates `public/data/sites.json` (catalogue and map).
It prints one line per site; check that the new site appears with the right size and 3 annotations.

For the catalogue picture, keep `npm.cmd run dev` running and open
http://127.0.0.1:5173/tools/thumbnails.html once. It saves `public/images/my_site.jpg`
(and renews the other thumbnails).

## 9. Check and publish

With `npm.cmd run dev` running, check:

- the site appears in **Geosites** (and in the filters) and on the **Map**
- the site page opens at a good view, the three points sit on the right features, the tour works
- the **Data & licence** tab shows the right author and licence
- on a phone-sized window (F12, then Ctrl+Shift+M)

Then publish:

```
git add .
git commit -m "Add geosite: my_site"
git push
```

GitHub Pages updates the online app about 2 minutes later. The original download in
`platform_tests/testbench/models/geosites/` is not stored in git; keep a copy elsewhere.

## Notes

- **Other formats:** OBJ, PLY or FBX models can be turned into .glb with Blender
  (File → Import, then File → Export → glTF 2.0, format "glTF Binary").
- **Point clouds** (LAS/LAZ from LiDAR) are not supported by the app; they would need Potree (see the platform tests).
- **Licence check:** never use a model whose licence does not allow sharing; the app shows every model publicly.
