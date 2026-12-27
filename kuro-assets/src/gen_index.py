"""Builds the category index for KURO scenes (no files are moved; glb/ and preview/ paths stay the same):
  index/assets.json            every asset: name, category, group, glb path, preview path, size (m), clips, swappable materials
  index/INDEX.md               bilingual category overview + how to load
  index/<category>.md          one page per category with contact sheets and a table
  index/sheets/<category>_N.jpg  contact sheets (48 thumbnails each)
  by_category/<category>/<name>.glb   symlinks into glb/ (browse by folder; the real files stay in glb/)
run after gen_catalog.py:  python3 gen_index.py
"""
import os, re, ast, json, shutil
from PIL import Image, ImageDraw, ImageFont

SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC)
IDX = os.path.join(ROOT, 'index'); SHEETS = os.path.join(IDX, 'sheets'); BYC = os.path.join(ROOT, 'by_category')

CATS = [  # id, Korean, English
    ('people', '사람·캐릭터', 'People & characters'),
    ('animals', '동물', 'Animals'),
    ('food', '음식·음료·요리', 'Food, drink & cooking'),
    ('home', '집·가구·생활', 'Home, furniture & daily life'),
    ('office_school', '사무실·학교·공부', 'Office, school & study'),
    ('korean', '한국 문화·전통', 'Korean culture & heritage'),
    ('vehicles', '탈것·건설', 'Vehicles & construction'),
    ('city', '도시·거리·가게', 'City, street & shopfronts'),
    ('buildings', '건물·랜드마크', 'Buildings & landmarks'),
    ('sets', '실내 세트·방', 'Rooms & walk-in sets'),
    ('yeouido', '여의도', 'Yeouido city set'),
    ('nature', '자연·날씨·우주', 'Nature, weather & space'),
    ('fx', '연출 효과·전환·인포그래픽', 'FX, transitions & infographics'),
    ('story', '드라마·코미디·사건', 'Drama, comedy & story props'),
    ('fun', '행사·놀이·스포츠·음악', 'Events, play, sports & music'),
    ('science', '과학·기술·의료', 'Science, tech & medical'),
    ('hero', '고퀄 일상 소품', 'HD everyday hero props'),
    ('misc', '기타', 'Other'),
]
MODCAT = {
    'a_study': 'office_school', 'a_money': 'story', 'a_office': 'office_school', 'a_outdoor': 'city', 'a_buildings': 'buildings',
    'a_characters': 'people', 'a_rooms': 'sets', 'a_home': 'home', 'a_meta': 'fx', 'a_light': 'fx', 'a_ground': 'nature', 'a_people': 'people',
    'a_diorama': 'sets', 'a_hero': 'hero', 'a_icons': 'fx', 'a_school': 'office_school', 'a_city2': 'vehicles', 'a_food': 'food', 'a_hero2': 'hero',
    'a_homekr': 'home', 'a_nature2': 'nature', 'a_rooms2': 'sets', 'a_meta2': 'fx', 'a_fx': 'fx', 'a_rooms3': 'sets', 'a_hero3': 'hero',
    'a_philo': 'story', 'a_landmarks': 'buildings', 'a_rooms4': 'sets', 'a_pov': 'fx', 'a_thinkers': 'people', 'a_info': 'fx', 'a_animals': 'animals',
    'a_clutter': 'city', 'a_historic': 'korean', 'a_mindscape': 'sets', 'a_transitions': 'fx', 'a_shopfronts': 'city', 'a_hands': 'people',
    'a_space': 'nature', 'a_water': 'nature', 'a_games': 'fun', 'a_science': 'science', 'a_works': 'vehicles', 'a_hanguk': 'korean', 'a_events': 'fun',
    'a_animals2': 'animals', 'a_sports': 'fun', 'a_music': 'fun', 'a_cooking': 'food', 'a_weather': 'nature', 'a_medical': 'science',
    'a_gadgets': 'science', 'a_playground': 'fun', 'a_office2': 'office_school', 'a_home2': 'home', 'a_hero_arch': 'buildings', 'a_museum': 'sets',
    'a_atmo': 'fx', 'a_wx': 'nature', 'a_wear': 'fx', 'a_tr2': 'fx', 'a_yd_landmarks': 'yeouido', 'a_set_yeouido': 'yeouido', 'a_human_hq3': 'people', 'a_human_hq': 'people',
    'a_props_hd1': 'hero', 'a_props_hd2': 'hero', 'a_props_hd3': 'hero', 'a_props_hd4': 'hero', 'a_props_hd5': 'hero', 'a_props_hd6': 'vehicles',
    'a_props_hd7': 'home', 'a_props_hd8': 'food', 'a_props_hd9': 'hero', 'a_props_hd10': 'korean', 'a_props_hd11': 'office_school',
    'a_props_hd12': 'home', 'a_props_hd13': 'story', 'a_props_hd14': 'fun', 'a_props_hd15': 'animals', 'a_props_hd16': 'animals',
    'a_props_hd17': 'hero', 'a_props_hd18': 'story', 'a_props_hd19': 'food', 'a_props_hd20': 'vehicles', 'a_props_hd21': 'fun',
    'a_props_hd22': 'fun', 'a_props_hd23': 'story', 'a_props_hd24': 'story', 'a_props_hd25': 'korean', 'a_props_hd26': 'fun',
    'a_props_hd27': 'korean', 'a_props_hd28': 'fun', 'a_props_hd29': 'science', 'a_props_hd30': 'science', 'a_props_hd31': 'animals',
    'a_props_hd32': 'food', 'a_props_hd33': 'nature', 'a_props_hd34': 'fun', 'a_props_hd35': 'home', 'a_props_hd36': 'fun', 'a_props_hd37': 'story', 'a_props_hd38': 'food', 'a_props_hd39': 'science', 'a_props_hd40': 'office_school', 'a_props_hd41': 'city', 'a_human_hq4': 'people', 'a_props_hd42': 'fun', 'a_props_hd43': 'vehicles', 'a_props_hd44': 'food', 'a_props_hd45': 'food', 'a_props_hd46': 'buildings', 'a_set_aptunit': 'sets', 'a_set_police': 'sets', 'a_set_office_floor': 'sets', 'a_set_classroom': 'sets', 'a_set_subway_car': 'sets', 'a_set_ward': 'sets', 'a_set_cafe': 'sets', 'a_set_small_rooms': 'sets', 'a_set_night_rooms': 'sets', 'a_set_salon_gym': 'sets', 'a_set_laundry_cinema': 'sets', 'a_set_court_elev': 'sets', 'a_set_er_jjim': 'sets', 'a_set_street_play': 'sets', 'a_set_river_alley': 'sets', 'a_set_school_rooftop': 'sets', 'a_set_market_funeral': 'sets', 'a_set_chair_interro': 'sets', 'a_set_press_lecture': 'sets', 'a_set_bank_realty': 'sets', 'a_set_officetel_carint': 'sets', 'a_set_church_nursery': 'sets', 'a_set_plane_hotel': 'sets', 'a_set_warehouse_pier': 'sets', 'a_hq_pets': 'animals', 'a_human_hq5': 'people', 'a_hq_pets2': 'animals', 'a_hq_birds': 'animals', 'a_hq_pets3': 'animals', 'a_human_hq6': 'people', 'a_set_mart_pharmacy': 'sets', 'a_set_platform_board': 'sets', 'a_set_library_prison': 'sets', 'a_set_bath_gallery': 'sets', 'a_set_pcbang_study': 'sets', 'a_set_cvs_pocha': 'sets', 'a_set_club_boutique': 'sets', 'a_set_news_pool': 'sets', 'a_set_vipward_golf': 'sets', 'a_set_hanjeong_law': 'sets', 'a_set_bridal_closet': 'sets', 'a_set_bus_country': 'sets', 'a_set_temple_shaman': 'sets', 'a_set_apt_stairs': 'sets', 'a_set_casino_gas': 'sets', 'a_set_beach_summit': 'sets', 'a_set_or_ktx': 'sets', 'a_set_bakery_flower': 'sets', 'a_set_omakase_barracks': 'sets', 'a_set_kitchen_dorm': 'sets', 'a_set_oktap_detective': 'sets', 'a_set_bunsik_photo': 'sets', 'a_set_camp_books': 'sets', 'a_set_hagwon_arcade': 'sets', 'a_set_motel_billiards': 'sets', 'a_set_xmas_vet': 'sets', 'a_set_teahouse_sewing': 'sets', 'a_set_ski_court': 'sets', 'a_set_yacht_helipad': 'sets', 'a_set_cellar_golf': 'sets', 'a_set_greenhouse_backstage': 'sets', 'a_set_dance_record': 'sets', 'a_set_boxing_morgue': 'sets', 'a_set_fire_tattoo': 'sets', 'a_set_loan_hanbang': 'sets', 'a_set_moving_terminal': 'sets', 'a_set_visit_showroom': 'sets', 'a_set_lab_situation': 'sets', 'a_set_quiz_cafeteria': 'sets', 'a_set_principal_nurse': 'sets', 'a_set_gate_paddy': 'sets', 'a_set_columbarium_aptyard': 'sets', 'a_set_jewelry_auction': 'sets', 'a_set_carwash_abandoned': 'sets', 'a_set_cablecar_wheelcab': 'sets', 'a_set_lotto_civic': 'sets', 'a_set_butcher_tteok': 'sets', 'a_set_barber_bath': 'sets', 'a_set_icu_ambulance': 'sets', 'a_set_bowling_rink': 'sets', 'a_set_reststop_streamer': 'sets', 'a_set_bunker_escape': 'sets', 'a_set_kids_esports': 'sets', 'a_set_photobooth_icecream': 'sets', 'a_set_catcafe_atelier': 'sets', 'a_set_hoe_greenhouse': 'sets', 'a_set_clubroom_lighthouse': 'sets', 'a_set_arcade_nail': 'sets', 'a_set_snowhanok_pilates': 'sets', 'a_set_senior_music': 'sets', 'a_set_postpartum_homeshop': 'sets', 'a_set_chicken_taekwondo': 'sets', 'a_set_banjiha_interview': 'sets', 'a_set_redevelop_matchmaker': 'sets', 'a_set_fishing_cleaner': 'sets', 'a_set_comiccafe_stationery': 'sets', 'a_set_pantry_smoking': 'sets', 'a_set_diner_phoneshop': 'sets', 'a_set_hardware_optician': 'sets', 'a_set_clinic_ultrasound': 'sets', 'a_set_tarot_pension': 'sets', 'a_set_construction_office': 'sets', 'a_set_tollgate_dabang': 'sets', 'a_set_locker_concourse': 'sets', 'a_set_countrystore_farm': 'sets', 'a_set_baggage_squad': 'sets', 'a_set_parcel_banchan': 'sets', 'a_set_guardpost_blood': 'sets', 'a_set_gukbap_pingpong': 'sets', 'a_set_restroom_underpass': 'sets', 'a_set_lpbar_footspa': 'sets', 'a_set_sciencelab_broadcast': 'sets', 'a_set_factory_coldstore': 'sets', 'a_set_teenroom_petsalon': 'sets', 'a_set_kimjang_cosmetics': 'sets', 'a_set_shelter_ferry': 'sets', 'a_set_izakaya_bandroom': 'sets', 'a_set_daycare_streetcart': 'sets', 'a_set_crosswalk_buffet': 'sets', 'a_set_controlroom_observatory': 'sets', 'a_set_aptlobby_schoolhall': 'sets', 'a_set_surgerywait_drivingtest': 'sets', 'a_set_bridgewalk_modelhouse': 'sets', 'a_set_tunnel_tennis': 'sets', 'a_set_hotellobby_pyebaek': 'sets', 'a_set_arrivals_passport': 'sets', 'a_set_prokitchen_hanbok': 'sets', 'a_set_fishboat_breakwater': 'sets', 'a_set_examhall_piloti': 'sets', 'a_set_campus_ginkgo': 'sets', 'a_set_pool_skilodge': 'sets', 'a_set_courthouse_prisongate': 'sets', 'a_set_phonebooth_cliff': 'sets', 'a_set_fansign_idoldorm': 'sets', 'a_set_crash_hosproof': 'sets', 'a_set_weddingdesk_ruralbus': 'sets', 'a_set_planetarium_vrarcade': 'sets', 'a_set_jesa_yutnori': 'sets', 'a_set_mri_range': 'sets', 'a_set_subwayexit_balcony': 'sets', 'a_set_filmset_lineup': 'sets', 'a_set_coinnorae_parktower': 'sets', 'a_set_gradgym_shoulder': 'sets', 'a_set_proposal_busdepot': 'sets', 'a_set_housegate_newsroom': 'sets', 'a_set_gardenwed_traderoom': 'sets', 'a_set_tankroof_videorental': 'sets', 'a_set_rehab_swanlake': 'sets', 'a_set_ballpark_lounge': 'sets', 'a_set_fishauction_hotspring': 'sets', 'a_set_cookshow_cinemalobby': 'sets', 'a_set_autorepair_icefish': 'sets', 'a_set_lanternfest_hostel': 'sets', 'a_set_chinarest_mapletrail': 'sets', 'a_set_bankvault_canola': 'sets', 'a_set_jettarmac_gravehill': 'sets', 'a_set_pawnshop_racetrack': 'sets', 'a_set_waterpark_drivein': 'sets', 'a_set_bamboo_burger': 'sets', 'a_set_pottery_teafield': 'sets', 'a_set_postoffice_tailor': 'sets', 'a_set_ramenshop_rafting': 'sets', 'a_set_fleamarket_sledding': 'sets', 'a_set_mudflat_archery': 'sets', 'a_set_cleanroom_stable': 'sets', 'a_set_containerport_radio': 'sets', 'a_set_museum_camper': 'sets', 'a_set_haunted_printshop': 'sets', 'a_set_baduk_waterfall': 'sets', 'a_set_climbing_windfarm': 'sets', 'a_set_saltfarm_telescope': 'sets', 'a_set_bikeshop_balloons': 'sets', 'a_set_bike_shop_hq': 'sets', 'a_set_skywalk_cobbler': 'sets', 'a_props_hd_cars2': 'vehicles', 'a_props_hd_trucks2': 'vehicles', 'a_props_hd_vans': 'vehicles', 'a_human_hq7': 'people', 'a_human_hq8': 'people', 'a_human_hq9': 'people', 'a_human_hq10': 'people', 'a_human_hq11': 'people', 'a_human_hq12': 'people', 'a_human_hq13': 'people', 'a_human_hq14': 'people', 'a_human_hq15': 'people', 'a_human_hq16': 'people', 'a_human_hq17': 'people', 'a_human_hq18': 'people', 'a_human_hq19': 'people', 'a_human_hq20': 'people', 'a_human_hq21': 'people', 'a_human_hq22': 'people', 'a_human_hq23': 'people', 'a_human_hq_v2': 'people',
}
def modcat(mod):
    if mod in MODCAT: return MODCAT[mod]
    if mod.startswith('a_lm_'): return 'buildings'
    if mod.startswith('a_set_'): return 'sets'
    return 'misc'

def groups():
    t = open(os.path.join(SRC, 'gen_catalog.py')).read()
    m = re.search(r'^GROUPS = (\[.*?\])\n', t, re.S | re.M)
    return ast.literal_eval(m.group(1))

def parse_catalog():
    title2mod = {title: mod for mod, title in groups()}
    out = []; cur = None
    for line in open(os.path.join(ROOT, 'CATALOG.md')):
        m = re.match(r'^## (.*) \((\d+)\)\s*$', line)
        if m: cur = m.group(1); continue
        m = re.match(r'^\| `([^`]+)` \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| (.*?) \| (.*?) \|', line)
        if m and cur:
            n = m.group(1)
            clips = [] if m.group(5).strip() == '-' else [c.strip() for c in m.group(5).split(',')]
            swap = [] if m.group(6).strip() == '-' else [c.strip() for c in m.group(6).split(',')]
            mod = title2mod.get(cur, '')
            out.append(dict(name=n, group=cur, module=mod, size_m=[float(m.group(2)), float(m.group(3)), float(m.group(4))], clips=clips, swappable=swap))
            continue
        m = re.match(r'^- `([^`]+)`', line)
        if m and cur == 'Other':
            out.append(dict(name=m.group(1), group='Other', module='', size_m=None, clips=[], swappable=[]))
    return out

def sheet(cat, items, k):
    cw, ch, cols, rows = 180, 200, 8, 6
    im = Image.new('RGB', (cols * cw, rows * ch), (24, 24, 27)); d = ImageDraw.Draw(im)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
    except Exception: font = None
    for i, a in enumerate(items):
        x, y = (i % cols) * cw, (i // cols) * ch
        p = os.path.join(ROOT, a['preview'])
        if os.path.exists(p):
            t = Image.open(p).convert('RGB'); t.thumbnail((cw - 6, ch - 24)); im.paste(t, (x + (cw - t.width) // 2, y + 3))
        d.text((x + 4, y + ch - 18), a['name'][3:][:26], fill=(235, 235, 235), font=font)
    p = os.path.join(SHEETS, f'{cat}_{k}.jpg'); im.save(p, quality=78); return os.path.relpath(p, ROOT)

def main():
    seen = set(); assets = []
    for a in parse_catalog():
        if a['name'] in seen: continue
        seen.add(a['name']); assets.append(a)
    os.makedirs(SHEETS, exist_ok=True)
    for f in os.listdir(SHEETS): os.remove(os.path.join(SHEETS, f))
    names = {c[0]: (c[1], c[2]) for c in CATS}
    for a in assets:
        a['category'] = modcat(a['module'])
        if a['name'].startswith('ka_yd_') or 'yeouido' in a['name']: a['category'] = 'yeouido'
        if a['name'] in ('ka_cat', 'ka_dog', 'ka_bird', 'ka_fish'): a['category'] = 'animals'
        a['category_ko'], a['category_en'] = names[a['category']]
        a['glb'] = f"glb/{a['name']}.glb"; a['preview'] = f"preview/{a['name']}.jpg"
        a['has_preview'] = os.path.exists(os.path.join(ROOT, a['preview']))
        a['size_mb'] = round(os.path.getsize(os.path.join(ROOT, a['glb'])) / 1e6, 2) if os.path.exists(os.path.join(ROOT, a['glb'])) else None
    by = {c[0]: [a for a in assets if a['category'] == c[0]] for c in CATS}
    # symlink folders
    if os.path.isdir(BYC): shutil.rmtree(BYC)
    for c, items in by.items():
        if not items: continue
        os.makedirs(os.path.join(BYC, c))
        for a in items:
            if os.path.exists(os.path.join(ROOT, a['glb'])): os.symlink(f"../../{a['glb']}", os.path.join(BYC, c, a['name'] + '.glb'))
    # json
    cats_json = [dict(id=c, ko=ko, en=en, count=len(by[c]), page=f'index/{c}.md') for c, ko, en in CATS if by[c]]
    json.dump(dict(total=len(assets), categories=cats_json, assets=assets), open(os.path.join(IDX, 'assets.json'), 'w'), ensure_ascii=False, indent=1)
    # category pages
    for c, ko, en in CATS:
        items = by[c]
        if not items: continue
        sheets = [sheet(c, items[i:i + 48], i // 48 + 1) for i in range(0, len(items), 48)]
        L = [f'# {ko} / {en} ({len(items)})', '', '[← 전체 목록 / all categories](INDEX.md)', '']
        L += [f'![{c} {i + 1}](../{s})' for i, s in enumerate(sheets)] + ['']
        grp = {}
        for a in items: grp.setdefault(a['group'], []).append(a)
        for g, its in grp.items():
            L += [f'## {g} ({len(its)})', '', '| asset | size w x d x h (m) | clips | preview |', '|---|---|---|---|']
            for a in its:
                sz = ' x '.join(f'{v:.2f}' for v in a['size_m']) if a['size_m'] else '-'
                pv = f"[jpg](../{a['preview']})" if a['has_preview'] else '-'
                L.append(f"| `{a['name']}` | {sz} | {', '.join(a['clips']) or '-'} | {pv} |")
            L.append('')
        open(os.path.join(IDX, f'{c}.md'), 'w').write('\n'.join(L))
    # overview
    L = ['# KURO 에셋 카테고리 색인 / asset index', '',
         f'모델 **{len(assets)}개**를 {len(cats_json)}개 카테고리로 나눴어요. 파일 위치(`glb/`, `preview/`)는 그대로라서 기존 장면 코드는 바뀌지 않아요.',
         f'**{len(assets)} assets** in {len(cats_json)} categories. Files stay in `glb/` and `preview/`, so existing scene paths keep working.', '',
         '| 카테고리 | category | id | 개수 | page |', '|---|---|---|---|---|']
    for cj in cats_json: L.append(f"| {cj['ko']} | {cj['en']} | `{cj['id']}` | {cj['count']} | [{cj['id']}.md]({cj['id']}.md) |")
    L += ['', '## 찾기 / finding an asset', '',
          '- 사진으로 고르기: 카테고리 페이지의 미리보기 시트 (`index/sheets/<id>_N.jpg`).',
          '- 폴더로 보기: `by_category/<id>/` (실제 파일 `glb/`를 가리키는 링크).',
          '- 코드로 찾기: `index/assets.json` (name, category, glb, preview, size_m, clips, swappable).',
          '- Browse visually with the sheets, by folder with `by_category/<id>/`, or in code with `index/assets.json`.', '',
          '## KURO 장면에 넣기 / loading into a KURO scene', '',
          'three.js (episode code): copy the GLB into the episode asset folder as before, then load and play a clip.', '',
          '```js', "import { KuroAssets } from './kuro_assets.js';            // kuro-assets/index/kuro_assets.js",
          "const lib = await KuroAssets.open('../kuro-assets');      // folder that holds index/assets.json and glb/",
          "lib.list('animals').map(a => a.name);                    // names in a category",
          "const { scene, play } = await lib.load('ka_human_hq');   // GLTF scene + clip helper",
          "scene.position.set(0, 0, -3); world.add(scene);",
          "play('walk');                                           // loops; play('wave', { once: true }) holds the last frame",
          "// in your render loop: lib.update(dt)", '```', '',
          'Blender (kuro2 renders):', '', '```python', 'import sys; sys.path.insert(0, "kuro-assets/index")',
          'import kuro_assets as ka', 'ka.list("yeouido")                          # names', 'ob = ka.load("ka_human_hq", loc=(0, 0, 0))     # imports the GLB, returns its root',
          'ka.play(ob, "talk")                         # sets that clip as the active action', '```', '',
          '규칙: 단위는 미터, 원점은 바닥 중앙, 정면은 three.js +Z(카메라 쪽). 자세한 내용은 [README](../README.md)와 [CATALOG](../CATALOG.md).']
    open(os.path.join(IDX, 'INDEX.md'), 'w').write('\n'.join(L))
    for cj in cats_json: print(f"{cj['id']:14s} {cj['count']:4d}  {cj['ko']}")
    print('total', len(assets))

if __name__ == '__main__':
    main()
