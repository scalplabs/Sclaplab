"""Writes kuro-assets/CATALOG.md: every GLB with its size (m), animation clips and swappable materials.
run: python3 gen_catalog.py
"""
import os, sys, json, struct, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB = os.path.join(ROOT, 'glb')
GROUPS = [('a_study', 'Study / desk'), ('a_money', 'Money'), ('a_office', 'Office'), ('a_outdoor', 'Street / outdoor'), ('a_buildings', 'Buildings'),
          ('a_characters', 'Characters (rigged)'), ('a_rooms', 'Rooms (cutaway interiors)'), ('a_home', 'Home furniture'), ('a_meta', 'Metaphor props'),
          ('a_light', 'Light & atmosphere'), ('a_ground', 'Ground tiles & backdrops'), ('a_people', 'More people & crowds'), ('a_diorama', 'Episode dioramas'),
          ('a_hero', 'Close-up hero props'), ('a_icons', '3D icons'), ('a_school', 'School, stage & filming'),
          ('a_city2', 'City 2: vehicles & street'), ('a_food', 'Food & drink'), ('a_hero2', 'Sculpted hero pieces'), ('a_homekr', 'Korean home life & desk'),
          ('a_nature2', 'Seasons & garden'), ('a_rooms2', 'Korean everyday rooms'), ('a_meta2', 'Metaphor props 2'),
          ('a_fx', 'Cartoon FX & bubbles'), ('a_rooms3', 'Korean everyday rooms 2'), ('a_hero3', 'Close-up hero props 2'), ('a_philo', 'Philosophy thought experiments'), ('a_landmarks', 'Landmarks & big movers'), ('a_rooms4', 'Idea interiors (gallery, court, cell, library, bath, lecture)'), ('a_pov', 'POV kits for 9:16 shorts'), ('a_thinkers', 'Rigged thinkers (philosophers)'), ('a_info', '3D infographics (charts, timeline, VS, digits)'), ('a_animals', 'Symbolic animals (rigged)'), ('a_clutter', 'Lived-in clutter & Korean street detail'), ('a_historic', 'Historic set pieces'), ('a_mindscape', 'Surreal mind-space sets'), ('a_transitions', 'Scene transitions & reveals'), ('a_shopfronts', 'Korean street shopfronts (modular facades)'), ('a_hands', 'Rigged hands & hand-held close-ups'), ('a_space', 'Space & cosmos'), ('a_water', 'Water & landscape set pieces'), ('a_games', 'Games & play (metaphor motion)'), ('a_science', 'Science & tech hero pieces'), ('a_works', 'Construction & emergency vehicles'),
    ('a_hanguk', 'Korean heritage & folk'),
    ('a_events', 'Seasonal events & mystery props'),
    ('a_animals2', 'More rigged animals'),
    ('a_sports', 'Sports & fitness set pieces'),
    ('a_music', 'Music instruments & performance gear'),
    ('a_cooking', 'Cooking action set'),
    ('a_weather', 'Weather & nature FX'),
    ('a_medical', 'Hospital & medical props'),
    ('a_gadgets', 'Gadgets & tech action set'), ('a_playground', 'Playground & public spaces'), ('a_office2', 'Office action set'), ('a_home2', 'Home chores & daily routine'), ('a_hero_arch', 'Hero architecture'), ('a_museum', 'Museum / grand-interior props'), ('a_lm_lighthouse', 'Landmark: lighthouse'), ('a_lm_clocktower', 'Landmark: clock tower'), ('a_lm_cathedral', 'Landmark: cathedral'), ('a_lm_operahouse', 'Landmark: opera house'), ('a_lm_skyscraper', 'Landmark: glass skyscraper'), ('a_lm_obstower', 'Landmark: observation tower'), ('a_lm_palace', 'Landmark: Korean palace hall'), ('a_lm_glasshouse', 'Landmark: glass palm house'), ('a_lm_castle', 'Landmark: fairytale castle'), ('a_set_themepark', 'Walk-in set: amusement park'), ('a_set_aquarium', 'Walk-in set: aquarium'), ('a_set_airport', 'Walk-in set: airport gate + airliner'), ('a_set_stadium', 'Walk-in set: football stadium'), ('a_set_station', 'Walk-in set: rail terminus + bullet train'), ('a_set_concert', 'Walk-in set: arena concert'), ('a_set_orbital', 'Walk-in set: space station'), ('a_set_datacenter', 'Walk-in set: data centre'), ('a_set_exchange', 'Walk-in set: stock exchange'), ('a_set_mansion', 'Walk-in set: hillside villa'), ('a_set_wedding', 'Walk-in set: wedding hall'), ('a_set_hq', 'Walk-in set: chairman floor'), ('a_set_restaurant', 'Walk-in set: rooftop restaurant'), ('a_set_hospital', 'Walk-in set: VIP hospital floor'), ('a_atmo', 'Atmosphere & background motion pack'), ('a_wx', 'Weather & time-of-day pack'), ('a_wear', 'Wear & tear decals'), ('a_tr2', 'Camera transitions'), ('a_set_garage', 'Walk-in set: underground car park'), ('a_set_hanok', 'Walk-in set: hanok head house'), ('a_yd_landmarks', 'Yeouido landmarks'), ('a_set_yeouido', 'Yeouido island set'), ('a_props_hd1', 'HD everyday hero props 1'), ('a_props_hd2', 'HD hero props 2'), ('a_props_hd3', 'HD hero props 3'), ('a_props_hd4', 'HD tools, sports & drama props'), ('a_props_hd5', 'HD everyday life & occasions'), ('a_props_hd6', 'HD vehicles & mobility'), ('a_props_hd7', 'HD furniture & home'), ('a_props_hd8', 'HD food & drink'), ('a_props_hd9', 'HD retro & business'), ('a_props_hd10', 'HD Korean culture & street food'), ('a_props_hd11', 'HD school, study & hobbies'), ('a_props_hd12', 'HD beauty, fashion & shopping'), ('a_props_hd13', 'HD makjang drama & news'), ('a_props_hd14', 'HD instruments & stage gear'), ('a_props_hd15', 'HD animals (sculpted & rigged)'), ('a_props_hd16', 'HD animals 2: farm & wild'), ('a_props_hd17', 'HD hand-held character props'), ('a_props_hd18', 'HD fantasy & sci-fi'), ('a_props_hd19', 'HD Korean food 2'), ('a_props_hd20', 'HD construction & car life'), ('a_props_hd21', 'HD holidays & celebrations'), ('a_props_hd22', 'HD sports & fitness 2'), ('a_props_hd23', 'HD crime & investigation'), ('a_props_hd24', 'HD slapstick comedy gags'), ('a_props_hd25', 'HD jjimjilbang & bathhouse'), ('a_props_hd26', 'HD outdoor seasons & leisure'), ('a_props_hd27', 'HD retro nostalgia & folk play'), ('a_props_hd28', 'HD traditional & folk instruments'), ('a_props_hd29', 'HD science desk & experiments'), ('a_props_hd30', 'HD space exploration'), ('a_props_hd31', 'HD pet life'), ('a_props_hd32', 'HD kitchen gadgets & snack machines'), ('a_props_hd33', 'HD garden & farm'), ('a_props_hd34', 'HD carnival & circus'), ('a_props_hd35', 'HD baby & kids room'), ('a_props_hd36', 'HD noraebang & fandom night'), ('a_props_hd37', 'HD army barracks life'), ('a_human_hq3', 'HQ rigged human'), ('a_props_hd38', 'HD fish market'), ('a_props_hd39', 'HD dental clinic'), ('a_props_hd40', 'HD bank branch'), ('a_props_hd41', 'HD apartment complex'), ('a_human_hq4', 'HQ rigged people (woman, suit, senior, students, chef, rider, doctor, nurse, police, grandma, office woman, worker, shirt man, ajeossi, tracksuit, hoodie)'), ('a_props_hd42', 'HD PC bang'), ('a_props_hd43', 'HD Korean street vehicles (taxi, police, buses, truck, scooter)'), ('a_props_hd44', 'HD convenience store interior'), ('a_props_hd45', 'HD pojangmacha street tent bar'), ('a_props_hd46', 'HD Korean city buildings (apartments, offices, shops, villa)'), ('a_set_aptunit', 'Walk-in set: Korean apartment unit (34 pyeong)'), ('a_set_police', 'Walk-in set: neighbourhood police box'), ('a_set_office_floor', 'Walk-in set: open-plan office floor'), ('a_set_classroom', 'Walk-in set: high-school classroom + corridor'), ('a_set_subway_car', 'Walk-in set: metro car interior'), ('a_set_ward', 'Walk-in set: hospital six-bed ward + nurse station'), ('a_set_cafe', 'Walk-in set: specialty cafe'), ('a_set_small_rooms', 'Walk-in sets: goshiwon room, rooftop room'), ('a_set_night_rooms', 'Walk-in sets: noraebang room, Korean BBQ hall'), ('a_set_salon_gym', 'Walk-in sets: hair salon, gym'), ('a_set_laundry_cinema', 'Walk-in sets: coin laundromat, cinema hall'), ('a_set_court_elev', 'Walk-in sets: courtroom, elevator'), ('a_set_er_jjim', 'Walk-in sets: emergency room, jjimjilbang'), ('a_set_street_play', 'Outdoor sets: bus-stop street, apartment playground'), ('a_set_river_alley', 'Outdoor sets: Han-river park, villa alley'), ('a_set_school_rooftop', 'Outdoor sets: school sports ground, rooftop bar'), ('a_set_market_funeral', 'Walk-in sets: traditional market, funeral hall'), ('a_set_chair_interro', 'Walk-in sets: chairman office, interrogation room'), ('a_set_press_lecture', 'Walk-in sets: press conference hall, university lecture hall'), ('a_set_bank_realty', 'Walk-in sets: bank branch, real-estate office'), ('a_set_officetel_carint', 'Walk-in sets: officetel studio, car interior'), ('a_set_church_nursery', 'Walk-in sets: church sanctuary, newborn nursery'), ('a_set_plane_hotel', 'Walk-in sets: airliner cabin, hotel room'), ('a_set_warehouse_pier', 'Sets: abandoned warehouse, seaside pier'), ('a_hq_pets', 'HQ rigged pets (Jindo dog, ginger cat)'), ('a_human_hq5', 'HQ rigged kids (elementary boy, elementary girl)'), ('a_hq_pets2', 'HQ rigged dogs 2 (Maltese, golden retriever, Shiba, corgi)'), ('a_hq_birds', 'HQ rigged city birds (pigeon, magpie, sparrow, crow)'), ('a_hq_pets3', 'HQ rigged cats 2 (black, white, tuxedo, calico)'), ('a_human_hq6', 'HQ rigged drama cast (teen boy, teen girl, chaebol heir, gangster boss, rich madam, young mom)'), ('a_set_mart_pharmacy', 'Walk-in sets: supermarket, pharmacy'), ('a_set_platform_board', 'Walk-in sets: subway platform with arriving train, executive boardroom'), ('a_set_library_prison', 'Walk-in sets: university library, prison cell block + visiting room'), ('a_set_bath_gallery', 'Walk-in sets: luxury bathroom, art gallery'), ('a_set_pcbang_study', 'Walk-in sets: PC bang, study cafe'), ('a_set_cvs_pocha', 'Walk-in sets: convenience store, pojangmacha tent bar'), ('a_set_club_boutique', 'Walk-in sets: nightclub, luxury boutique'), ('a_set_news_pool', 'Walk-in sets: TV news studio, hotel indoor pool'), ('a_set_vipward_golf', 'Walk-in sets: hospital VIP suite, screen-golf room'), ('a_set_hanjeong_law', 'Walk-in sets: Korean restaurant private room, law-firm partner office'), ('a_set_bridal_closet', 'Walk-in sets: bride waiting room, luxury dress room'), ('a_set_bus_country', 'Walk-in sets: city bus interior, countryside house yard'), ('a_set_temple_shaman', 'Walk-in sets: Buddhist temple main hall, fortune teller shrine room'), ('a_set_apt_stairs', 'Walk-in sets: apartment corridor + elevator hall, emergency stairwell'), ('a_set_casino_gas', 'Sets: VIP casino room, roadside gas station'), ('a_set_beach_summit', 'Sets: east-coast beach, mountain summit'), ('a_set_or_ktx', 'Sets: hospital operating room, high-speed train cabin'), ('a_set_bakery_flower', 'Sets: bakery cafe, flower shop'), ('a_set_omakase_barracks', 'Sets: omakase sushi bar, army barracks room'), ('a_set_kitchen_dorm', 'Sets: penthouse kitchen, university dorm room'), ('a_set_oktap_detective', 'Sets: rooftop room with terrace, private detective office'), ('a_set_bunsik_photo', 'Sets: bunsik snack restaurant, photo studio'), ('a_set_camp_books', 'Sets: forest campsite, independent bookstore'), ('a_set_hagwon_arcade', 'Sets: cram school classroom, claw-machine arcade'), ('a_set_motel_billiards', 'Sets: motel room, billiards hall'), ('a_set_xmas_vet', 'Sets: Christmas plaza with ice rink, animal hospital'), ('a_set_teahouse_sewing', 'Sets: traditional tea house, garment sewing workshop'), ('a_set_ski_court', 'Sets: ski slope with chairlift, outdoor basketball court'), ('a_set_yacht_helipad', 'Sets: superyacht aft deck, rooftop helipad with helicopter'), ('a_set_cellar_golf', 'Sets: private wine cellar, golf course hole'), ('a_set_greenhouse_backstage', 'Sets: botanical glasshouse, idol backstage dressing room'), ('a_set_dance_record', 'Sets: dance practice studio, recording studio'), ('a_props_hd_cars2', 'HD vehicles 2: chairman limousine, sports car, ambulance'), ('a_props_hd_trucks2', 'HD trucks 2: fire engine, garbage truck, food truck'), ('a_props_hd_vans', 'HD vans: parcel box truck, black minivan, camper van'), ('a_human_hq7', 'HQ rigged drama cast 2 (chairman, secretary, bodyguard, groom, bride, prisoner)'), ('a_human_hq8', 'HQ rigged drama cast 3 (detective, news anchor, woman doctor, grandpa, idol, housekeeper)'), ('a_human_hq9', 'HQ rigged drama cast 4 (soldier, college student, barista, woman lawyer, flight attendant, street guy)'), ('a_human_hq10', 'HQ rigged drama cast 5 (heiress, teacher, intern, security guard, cleaner, hiker)')]
SWAP = {'Screen', 'Chalkboard', 'Menu', 'NameTag', 'Signboard', 'Sign0', 'Sign1', 'Sign2', 'AdPanel', 'ScrollPage', 'Whiteboard', 'ProjScreen', 'PageL', 'PageR', 'LetterPaper', 'Wallpaper'}

def glb_json(p):
    with open(p, 'rb') as f:
        f.read(12); ln, _ = struct.unpack('<II', f.read(8)); return json.loads(f.read(ln))

def bbox(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=p)
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3); mx = -mn
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or not o.visible_get(): continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    d = mx - mn
    return d.x, d.y, d.z   # importer converts to z-up: w (x), depth (y), height (z)

def main():
    seen = set(); out = ['# KURO asset catalog', '', 'Generated by `src/gen_catalog.py`. Sizes are metres (width x depth x height). Clips are glTF animation names.', '']
    total = 0
    for mod, title in GROUPS:
        try: names = list(importlib.import_module(mod).ASSETS)
        except Exception as e:
            print('skip', mod, e); continue
        rows = []
        for n in names:
            p = os.path.join(GLB, n + '.glb')
            if not os.path.exists(p): continue
            j = glb_json(p); seen.add(n)
            clips = [a.get('name', '') for a in j.get('animations', [])]
            mats = sorted({m.get('name', '') for m in j.get('materials', [])} & SWAP)
            w, d, h = bbox(p)
            rows.append(f'| `{n}` | {w:.2f} x {d:.2f} x {h:.2f} | {", ".join(clips) or "-"} | {", ".join(mats) or "-"} |')
        if rows:
            out += [f'## {title} ({len(rows)})', '', '| asset | size (m) | clips | swappable materials |', '|---|---|---|---|'] + rows + ['']
            total += len(rows)
    skip = set(filter(None, os.environ.get('CATALOG_SKIP', '').split(',')))  # GLBs of a batch not committed yet
    rest = sorted(f[:-4] for f in os.listdir(GLB) if f.endswith('.glb') and f[:-4] not in seen and f[:-4] not in skip)
    if rest:
        out += [f'## Other ({len(rest)})', ''] + [f'- `{n}`' for n in rest] + ['']; total += len(rest)
    out.insert(3, f'**{total} assets.**'); out.insert(4, '')
    open(os.path.join(ROOT, 'CATALOG.md'), 'w').write('\n'.join(out))
    print('catalog', total)

main()
