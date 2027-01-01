#!/usr/bin/env bash
# Builds everything the website shows, from the plan. bash make.sh [step ...]   steps: get materials model hide pack walk light publish
set -euo pipefail; cd "$(dirname "$0")"; P=${PYTHON:-python3}; SPP=${SPP:-40}; mkdir -p out web/g web/t assets/acg tex
steps=${*:-get materials model hide pack walk light publish}
for s in $steps; do echo "== $s"; case $s in
  get)        # free scans, about 700 MB
    list() { $P -c "import json,sys;print(*json.load(open('assets.json'))[sys.argv[1]])" "$1"; }
    $P src/assets.py models 1k $(list models); $P src/assets.py textures 1k $(list textures); $P src/assets.py hdris 2k $(list skies)
    mkdir -p assets/hdri4; for h in $(list skies); do [ -s assets/hdri4/$h.hdr ] || curl -fsS -o assets/hdri4/$h.hdr "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/${h}_4k.hdr"; done
    for a in $(list ambientcg); do [ -d assets/acg/$a ] || { mkdir -p assets/acg/$a; curl -fsSL -o assets/acg/$a/m.zip "https://ambientcg.com/get?file=${a}_2K-JPG.zip"; (cd assets/acg/$a && unzip -qo m.zip); }; done
    cp jaali.png assets/; cp ../light/geo.json assets/; zcat ../light/geo.bin.gz > assets/geo.bin; $P src/hdr.py ;;
  materials)  $P src/mktex.py ;;                       # the house's own colours on those scans
  model)      $P src/build.py ;;                       # out/home.blend, to open in Blender
  hide)       $P src/web_scene.py all; cp out/web.pkl out/web_locked.pkl; SCALE=.5 $P src/bake.py ao 24 f0,f1,f2,f3,out; $P src/hidden.py ;;   # faces nobody can ever see
  pack)       $P src/web_scene.py; cp out/web.pkl out/web_locked.pkl; $P src/textures.py; $P src/walkmap.py; $P src/export.py geo; $P src/sky.py; $P src/trees.py ;;
  walk)       $P src/walkmap.py; $P src/sitedata.py ;;
  light)      for z in f0 out f1 f2 f3; do for k in day eve; do $P src/bake.py $k "$SPP" $z; done; done; $P src/export.py light ;;   # the slow one, over an hour
  publish)    mkdir -p ../../apps/web/src/home; cp -r web/. ../../apps/web/src/home/; (cd ../.. && npm run build && node packages/house/seen.cjs && npm run build && node packages/house/thumbs.cjs && npm run build) ;;
  *) echo "I don't know the step $s"; exit 1 ;;
esac; done
