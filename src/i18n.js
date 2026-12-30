// Languages of the app: English (default) and Hungarian.
// The texts of the pages are written in English in the code; t() returns the Hungarian version when the app is
// in Hungarian. Site texts (descriptions, tour points…) come from the "hu" part of each data file (see data/store.js).
// The choice is remembered on this device. ?lang=en or ?lang=hu in the address sets it for one visit only
// (used by the study page, which always shows the app in English).

const KEY = 'geosite-lang';
const LANGS = ['en', 'hu'];
const forced = new URLSearchParams(location.search).get('lang');
const saved = (() => { try { return localStorage.getItem(KEY); } catch { return null; } })();

export const lang = LANGS.includes(forced) ? forced
  : LANGS.includes(saved) ? saved
  : (navigator.language || '').toLowerCase().startsWith('hu') ? 'hu' : 'en';

/** Switch language and show the page again in it. */
export function setLang(l) {
  try { localStorage.setItem(KEY, l); } catch { /* private mode: only this visit */ }
  const u = new URL(location.href);
  u.searchParams.delete('lang');
  location.replace(u.toString());   // same page, now in the other language
  if (u.toString() === location.href) location.reload();
}

/** Text in the current language; {name} parts are filled from vars. A '|…' ending only tells apart words used in two places. */
export function t(en, vars = {}) {
  const s = (lang === 'hu' && HU[en]) || en.split('|')[0];   // 'About|tab': same English word, different Hungarian one
  return s.replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? '');
}

/** Number with the decimal sign of the language (4.4 → 4,4 in Hungarian). */
export const num = (x, digits = 1) => {
  const s = Number(x).toFixed(digits);
  return lang === 'hu' ? s.replace('.', ',') : s;
};

const HU = {
  // header, footer
  'Skip to content': 'Ugrás a tartalomra',
  'Menu': 'Menü',
  'Home': 'Kezdőlap',
  'Geosites': 'Geotópok',
  'Map': 'Térkép',
  'Your model': 'Saját modell',
  'About': 'Névjegy',
  'Prototype · thesis project · 3D models CC BY 4.0 (credits on each site page) · map © OpenStreetMap contributors':
    'Prototípus · szakdolgozati projekt · 3D modellek: CC BY 4.0 (a szerzők az egyes oldalakon) · térkép © OpenStreetMap közreműködők',
  'Explore geological heritage sites from Hungary and Europe as interactive 3D models.':
    'Magyarországi és európai földtani értékek interaktív 3D modellekben.',
  'Could not load the site list.': 'A helyszínek listája nem tölthető be.',

  // values used in filters and cards
  'Hungary': 'Magyarország', 'United Kingdom': 'Egyesült Királyság', 'Greece': 'Görögország', 'Germany': 'Németország',
  'Limestone': 'Mészkő', 'Metamorphic': 'Metamorf', 'Sandstone & shale': 'Homokkő és agyagpala', 'Volcanic': 'Vulkáni',
  'Cenozoic': 'Kainozoikum', 'Mesozoic': 'Mezozoikum', 'Palaeozoic': 'Paleozoikum', 'Palaeozoic–Mesozoic': 'Paleozoikum–mezozoikum',

  // home
  'Open {name}': '{name} megnyitása',
  'Explore geosites in 3D': 'Fedezd fel a geotópokat 3D‑ben',
  'Turn real rock formations from Hungary and Europe in your browser, follow short guided tours and find out how they formed. Nothing to install.':
    'Forgass valódi magyarországi és európai sziklaképződményeket a böngésződben, kövesd a rövid vezetett túrákat, és tudd meg, hogyan keletkeztek. Semmit sem kell telepíteni.',
  'Browse geosites': 'Geotópok böngészése',
  'Open the map': 'Térkép megnyitása',
  'Elsewhere in Europe': 'Európa más részein',
  'How it works': 'Hogyan működik?',
  '<b>Choose a site</b> on the map or in the list.': '<b>Válassz egy helyszínt</b> a térképen vagy a listában.',
  '<b>Turn the 3D model</b>: drag to rotate, scroll or pinch to zoom.': '<b>Forgasd a 3D modellt</b>: húzással forgatsz, görgetéssel vagy két ujjal nagyítasz.',
  '<b>Follow the numbered points</b> of the guided tour.': '<b>Kövesd a számozott pontokat</b> a vezetett túrán.',
  '<b>Read the geology</b> and where the data comes from.': '<b>Olvasd el a földtani leírást</b> és az adatok forrását.',

  // catalogue
  'Search': 'Keresés',
  'Search…': 'Keresés…',
  'Search on the map…': 'Keresés a térképen…',
  'Search geosites on the map': 'Geotópok keresése a térképen',
  '{n} found': '{n} találat',
  'No geosite – press Enter to find this place': 'Nincs geotóp – Enterrel megkeressük a helyet',
  'Searching…': 'Keresés…',
  'Place not found': 'A hely nem található',
  'Nearest geosite:': 'Legközelebbi geotóp:',
  'Place search is not available right now': 'A helykeresés most nem érhető el',
  'Place search needs an internet connection': 'A helykereséshez internetkapcsolat kell',
  'Search sites, rocks, countries…': 'Helyek, kőzetek, országok keresése…',
  'Search geosites by name, country, rock type or model creator': 'Geotópok keresése név, ország, kőzettípus vagy a modell készítője szerint',
  'search: “{q}”': 'keresés: „{q}”',
  'Country': 'Ország',
  'Rock type': 'Kőzettípus',
  // tag explanations on the cards (ui.js TIPS)
  'Type of site: a natural underground space, here with dripstones made by dripping water.': 'Helyszín típusa: természetes föld alatti üreg, itt csepegő víz által képzett cseppkövekkel.',
  'Type of site: a landform made when water slowly dissolves limestone.': 'Helyszín típusa: felszíni forma, amely akkor jön létre, amikor a víz lassan oldja a mészkövet.',
  'Type of site: a shallow cave under an overhanging cliff.': 'Helyszín típusa: sekély barlang egy kiugró sziklafal alatt.',
  'Type of site: the wall of an old quarry, where the rock layers can be seen.': 'Helyszín típusa: egy régi kőfejtő fala, ahol látszanak a kőzetrétegek.',
  'Type of site: rock layers that were bent (folds) and pushed over each other (thrusts), seen in a sea cliff.': 'Helyszín típusa: meghajlott (redők) és egymásra tolódott (feltolódások) kőzetrétegek egy tengerparti sziklafalban.',
  'Type of site: a place where erosion has cut through a rock sheet pushed over other rocks, so the older rocks below can be seen.': 'Helyszín típusa: olyan hely, ahol az erózió átvágta a más kőzetekre tolódott takarót, így látszanak az alatta lévő idősebb kőzetek.',
  'Type of site: round lava “pillows” that form when lava erupts under water.': 'Helyszín típusa: kerek láva-„párnák”, amelyek víz alatti kitöréskor keletkeznek.',
  'Type of site: a shape carved out of the rock by water, wind and frost.': 'Helyszín típusa: a víz, a szél és a fagy által a kőzetből kifaragott forma.',
  'Type of site: lava that cracked into tall columns as it cooled.': 'Helyszín típusa: láva, amely hűlés közben magas oszlopokra repedezett.',
  'Rock type: a sedimentary rock made mostly of calcite, often from the shells of sea animals.': 'Kőzettípus: főleg kalcitból álló üledékes kőzet, gyakran tengeri állatok vázaiból.',
  'Rock type: sedimentary rocks made of sand grains (sandstone) or fine mud (shale).': 'Kőzettípus: homokszemcsékből (homokkő) vagy finom iszapból (agyagpala) álló üledékes kőzetek.',
  'Rock type: rocks changed by heat and pressure deep in the Earth.': 'Kőzettípus: a Föld mélyén hő és nyomás hatására átalakult kőzetek.',
  'Rock type: rocks formed from lava that cooled at or near the surface.': 'Kőzettípus: a felszínen vagy annak közelében kihűlt lávából keletkezett kőzetek.',
  'Age: Cenozoic era, from 66 million years ago until today.': 'Kor: kainozoikum, 66 millió évvel ezelőttől napjainkig.',
  'Age: Mesozoic era, 252–66 million years ago, the time of the dinosaurs.': 'Kor: mezozoikum, 252–66 millió évvel ezelőtt, a dinoszauruszok kora.',
  'Age: Palaeozoic era, 539–252 million years ago.': 'Kor: paleozoikum, 539–252 millió évvel ezelőtt.',
  'Age: from the Palaeozoic to the Mesozoic era, about 539–66 million years ago.': 'Kor: a paleozoikumtól a mezozoikumig, kb. 539–66 millió évvel ezelőtt.',
  'Point at or tap a tag to see what it means.': 'Mutasson vagy koppintson egy címkére a jelentéséért.',
  'Age': 'Kor',
  'All countries': 'Minden ország',
  'All rock types': 'Minden kőzettípus',
  'Any age': 'Bármilyen kor',
  'Show on map': 'Megjelenítés a térképen',
  'Results': 'Találatok',
  '{n} of {total} geosites': '{n} / {total} geotóp',
  'No geosite matches these filters.': 'Egy geotóp sem felel meg ezeknek a szűrőknek.',
  'Clear filters': 'Szűrők törlése',

  // map
  'other countries': 'más országok',
  '· pins show the site or the nearest access point': '· a jelölők a helyszínt vagy a legközelebbi megközelítési pontot mutatják',
  'Open 3D model': '3D modell megnyitása',
  'Close': 'Bezárás',

  // site page
  'Loading…': 'Betöltés…',
  'Site not found': 'A helyszín nem található',
  'Back to all geosites': 'Vissza az összes geotóphoz',
  '← All geosites': '← Összes geotóp',
  'Interactive 3D model of {name}. The guided tour below describes the numbered points in text.':
    '{name} interaktív 3D modellje. Az alábbi vezetett túra szövegesen is leírja a számozott pontokat.',
  'Loading 3D model…': '3D modell betöltése…',
  'Loading 3D model… {got} of {total} MB': '3D modell betöltése… {got} / {total} MB',
  'Loading more detail…': 'Részletesebb modell betöltése…',
  'Viewer tools': 'Nézegető eszközei',
  'Back to start view': 'Vissza a kezdő nézethez',
  'Hide points': 'Pontok elrejtése',
  'Show points': 'Pontok megjelenítése',
  'Show or hide points': 'Pontok megjelenítése vagy elrejtése',
  'Measure a distance': 'Távolság mérése',
  'Measure': 'Mérés',
  'Measuring is not available: this model has no real scale': 'A mérés nem érhető el: ennek a modellnek nincs valódi mérete',
  'Measuring is available when the full model has loaded': 'A mérés a teljes modell betöltése után érhető el',
  'Full screen': 'Teljes képernyő',
  'Copy link to this view': 'Link másolása ehhez a nézethez',
  'Copy link': 'Link másolása',
  'model by {c}': 'modell: {c}',
  'Directions': 'Útvonal',
  'in a straight line': 'légvonalban',
  'by road': 'közúton',
  'about {t} by car': 'autóval kb. {t}',
  'Drag to turn · pinch to zoom': 'Húzással forgatás · két ujjal nagyítás',
  'Drag to turn · scroll to zoom · right-drag to move': 'Húzással forgatás · görgetéssel nagyítás · jobb gombbal mozgatás',
  'Drag to turn · scroll to zoom · right-drag to move · keys ← → for the tour': 'Húzással forgatás · görgetéssel nagyítás · jobb gombbal mozgatás · ← → billentyűk: túra',
  'Click two points on the model.': 'Kattints két pontra a modellen.',
  'Now click the second point.': 'Most kattints a második pontra.',
  'Click a new point to measure again.': 'Új méréshez kattints egy új pontra.',
  'Done': 'Kész',
  'About|tab': 'Leírás',
  'Geology': 'Földtan',
  'Model creator and data': 'A modell készítője és adatai',
  'Where': 'Hol',
  'Protected': 'Védettség',
  'Photo': 'Fotó',
  'Rock': 'Kőzet',
  'Type': 'Típus',
  'How it formed': 'Hogyan keletkezett?',
  'In more depth': 'Részletesebben',
  '3D model': '3D modell',
  'Licence': 'Licenc',
  'Original': 'Eredeti',
  '(compressed for the web)': '(webre tömörítve)',
  'Method': 'Módszer',
  'Scale': 'Méretarány',
  'Real size in metres (about {size})': 'Valódi méret méterben (kb. {size})',
  'No real scale – measuring is switched off': 'Nincs valódi méret – a mérés ki van kapcsolva',
  'File size': 'Fájlméret',
  'phone and tablet version: {mb} MB, half the triangles, smaller textures': 'telefonos és tabletes változat: {mb} MB, feleannyi háromszög, kisebb textúrák',
  'Shown on this device': 'Ezen az eszközön',
  'phone and tablet version': 'telefonos és tabletes változat',
  'full version': 'teljes változat',
  'Sources': 'Források',
  'Save for offline use': 'Mentés offline használatra',
  'Going to the site? Save it now ({mb} MB) to use it without internet.': 'A helyszínre készülsz? Mentsd el most ({mb} MB), hogy internet nélkül is használhasd.',
  '✓ Saved on this device': '✓ Elmentve ezen az eszközön',
  'This site also opens without internet.': 'Ez a helyszín internet nélkül is megnyílik.',
  'Saving… {p} %': 'Mentés… {p} %',
  'Saving failed. Check the internet connection and try again.': 'A mentés nem sikerült. Ellenőrizd az internetkapcsolatot, és próbáld újra.',
  'No internet connection – sites you have opened or saved still work.': 'Nincs internetkapcsolat – a már megnyitott vagy elmentett helyszínek így is működnek.',
  'QR code': 'QR-kód',
  'QR code that opens this geosite': 'QR-kód, amely megnyitja ezt a geotópot',
  'For signs at the site: the code opens this page on a phone.': 'Helyszíni táblákhoz: a kód telefonon megnyitja ezt az oldalt.',
  'Print a sign with a QR code': 'QR-kódos tábla nyomtatása',
  '← Back to the site': '← Vissza a helyszínhez',
  'Print': 'Nyomtatás',
  'Scan to see this geosite in 3D on your phone': 'Olvasd be, és nézd meg ezt a geotópot 3D-ben a telefonodon',
  'Try again': 'Újrapróbálás',
  'The 3D view stopped, probably because the device ran low on graphics memory.':
    'A 3D nézet leállt, valószínűleg mert az eszköz grafikus memóriája elfogyott.',
  'This browser or device cannot show 3D models (WebGL is off or not supported).<br>You can still read about the site and follow the tour below.':
    'Ez a böngésző vagy eszköz nem tud 3D modellt megjeleníteni (a WebGL ki van kapcsolva vagy nem támogatott).<br>A helyszín leírását és az alábbi túrát így is elolvashatod.',
  'More detail could not be loaded.': 'A részletesebb modell nem tölthető be.',
  'The 3D model could not be loaded. Check the internet connection.': 'A 3D modell nem tölthető be. Ellenőrizd az internetkapcsolatot.',
  'Guided tour': 'Vezetett túra',
  '{n} points': '{n} pont',
  'Follow {n} numbered points on the model, or click any number on the model.':
    'Kövesd a modell {n} számozott pontját, vagy kattints bármelyik számra a modellen.',
  'Start tour ›': 'Túra indítása ›',
  'Point {n}': '{n}. pont',
  'Overview': 'Áttekintés',
  'Previous': 'Előző',
  'Next ›': 'Következő ›',
  'Finish': 'Befejezés',
  'Link to this view copied': 'A nézet linkje vágólapra másolva',
  'Link copied': 'Link vágólapra másolva',
  'height difference {d}': 'szintkülönbség {d}',
  'Point {n}: {title}': '{n}. pont: {title}',

  // open your own model
  'Open your own model': 'Saját modell megnyitása',
  'View a 3D model from your own computer with the same tools as the geosites: turn, zoom, measure and full screen.':
    'Nézd meg a saját számítógépeden lévő 3D modellt ugyanazokkal az eszközökkel, mint a geotópokat: forgatás, nagyítás, mérés és teljes képernyő.',
  'Drop a .glb file here': 'Húzz ide egy .glb fájlt',
  ' or click to choose a file': ' vagy kattints a fájl kiválasztásához',
  'Your file stays on this device: it is opened in your browser and not uploaded anywhere. Closing or leaving the page removes it.':
    'A fájl ezen az eszközön marad: a böngésződ nyitja meg, és sehova sem töltődik fel. Az oldal bezárásakor vagy elhagyásakor eltűnik.',
  'Interactive 3D view of your own model': 'A saját modelled interaktív 3D nézete',
  'Interactive 3D view of {name}': '{name} interaktív 3D nézete',
  'Opening model…': 'Modell megnyitása…',
  "Tick 'The model is in metres' to measure": "A méréshez jelöld be: „A modell méterben van”",
  'The model is in metres (switches on measuring)': 'A modell méterben van (bekapcsolja a mérést)',
  'glTF files have no fixed unit. Many scanning apps (for example Scaniverse or Polycam) export in metres; tick the box only if you know the scale is real.':
    'A glTF-fájloknak nincs rögzített mértékegységük. Sok szkennelő alkalmazás (például a Scaniverse vagy a Polycam) méterben exportál; csak akkor jelöld be, ha biztosan valódi a méret.',
  'Open another file': 'Másik fájl megnyitása',
  'Which files work?': 'Milyen fájlok működnek?',
  '<b>.glb</b> (glTF binary), the usual export of scanning and photogrammetry apps and of Sketchfab downloads. Draco and Meshopt compression are supported.':
    '<b>.glb</b> (bináris glTF), a szkennelő és fotogrammetriai alkalmazások és a Sketchfab-letöltések szokásos formátuma. A Draco- és Meshopt-tömörítés támogatott.',
  '<b>.gltf</b> only if textures are embedded in the file; a .gltf with separate image files cannot be opened this way.':
    '<b>.gltf</b> csak akkor, ha a textúrák a fájlba vannak ágyazva; a külön képfájlokat használó .gltf így nem nyitható meg.',
  'Other formats (OBJ, PLY, LAS) can be converted to .glb with free tools such as Blender.':
    'Más formátumok (OBJ, PLY, LAS) ingyenes eszközökkel, például a Blenderrel alakíthatók .glb-vé.',
  'Files over about 100 MB may be slow, especially on phones.': 'A kb. 100 MB-nál nagyobb fájlok lassúak lehetnek, főleg telefonon.',
  'Please choose a .glb or .gltf file': 'Kérlek, válassz egy .glb vagy .gltf fájlt',
  'This file is larger than {mb} MB – too big to open in a browser': 'Ez a fájl nagyobb {mb} MB-nál – túl nagy ahhoz, hogy böngészőben megnyíljon',
  'This file could not be opened. A .gltf file with separate texture files is a common cause – try a .glb.':
    'Ez a fájl nem nyitható meg. Gyakori ok a külön textúrafájlokat használó .gltf – próbálj egy .glb-t.',
  'File': 'Fájl',
  'Triangles': 'Háromszögek',
  'Size': 'Méret',
  'units': 'egység',
  '(= metres if the model is in metres)': '(= méter, ha a modell méterben van)',
  'Opened in': 'Megnyitási idő',
};
