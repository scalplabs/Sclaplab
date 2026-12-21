# Yeouido: the GPT base file merged with the KURO detail

Two packed Blender files (Blender 5.3), each split in two because GitHub takes files up to 100 MB.

Join them on Mac in Terminal, in this folder:

```
cat yeouido_merged_day.blend.part_* > yeouido_merged_day.blend
cat yeouido_merged_night.blend.part_* > yeouido_merged_night.blend
```

- `yeouido_merged_day.blend`: the GPT file's look (its sun and sky) with the detail added.
- `yeouido_merged_night.blend`: the same city at night: window lights, aviation lights, uplights on the landmarks,
  the gold 63 Building, a night sky and a dark river. Render with Cycles.

What the merge did (`src/merge_gpt.py`):
- base: the GPT file's terrain, road network (kerbs, markings, tactile paving, signals, lamps), park, 16k trees,
  bridges, the rest of Seoul and its 20 cameras
- the researched landmark models (63, Parc1 with The Hyundai and Fairmont, IFC with Conrad, FKI, KRX, the National
  Assembly) replace GPT's simple blocks, fitted to the real positions and angles from the GPT/OSM footprints
- the other 56 named buildings rebuilt at their real footprints and heights with the KURO kit, plus Brighten Yeouido
- Korean signage on 60 buildings with the real company and building names
- GPT parts that belonged to the replaced buildings (fins, cladding, rooftop plant, the Assembly dome) were cut out
- the 63 Building site, which bulged up to 38 m in the GPT terrain, was flattened
- West Yeouido (`src/a_yd_west.py`): all 118 GPT footprints there rebuilt: the Assembly Library with its granite
  colonnade, the Members' Office Building, Sarangjae (hanok), KBS main building with its mast and letters, KBS new
  building and KBS Hall, Yoido Full Gospel Church with its red neon cross, the office grid, and cherry trees with
  lamps along Yunjung-ro
