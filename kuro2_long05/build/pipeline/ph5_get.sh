#!/bin/bash
# Poly Haven (CC0) textures and HDRIs for long05
cd "$(dirname "$0")/ph5"; f(){ [ -s "$2" ] || curl -sf -m 100 -o "$2" "$1" || echo "FAIL $1"; }
T=https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k; H=https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr
for t in oak_veneer_01 wood_table_worn wood_table_001 plastered_wall_02 snow_02 asphalt_02 concrete_floor_02 wood_cabinet_worn_long; do for m in diff nor_gl rough; do f $T/$t/${t}_${m}_2k.jpg tex/${t}_${m}.jpg & done; done
for h in decor_shop storeroom small_empty_room_1; do f $H/2k/${h}_2k.hdr hdr/$h.hdr & done
f $H/4k/shanghai_bund_4k.hdr hdr/shanghai_bund.hdr & f $H/4k/modern_evening_street_4k.hdr hdr/evening_street.hdr & wait
