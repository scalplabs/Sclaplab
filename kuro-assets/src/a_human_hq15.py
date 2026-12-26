"""HQ drama cast 10 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
daycare teacher (pastel yellow top, jeans, bob), beauty advisor (black skirt suit, long hair), ferry captain (navy
suit with tie and white cap, older), pet groomer (teal top, black trousers, long hair), drummer (black top, ripped
grey jeans) and science teacher (white long lab coat over a shirt and tie).  Made for the newer walk-in sets
(daycare, cosmetics floor, ferry cabin, pet salon, band room, science lab).  run: python3 a_human_hq15.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_human_hq3 as H3
from kit import build
import copy

BASE = copy.deepcopy(H3.CFG)
FY = {'macrodetails_asian-female-young': .78, 'macrodetails_caucasian-female-young': .22,
      'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6, 'macrodetails_universal-female-young-averagemuscle-minweight': .25}
MY = {'macrodetails_asian-male-young': .8, 'macrodetails_caucasian-male-young': .2}
W = lambda c: {'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04), **c}
VARIANTS = {
    'ka_human_hq_daycare_teacher': dict(mix=FY, height=1.61, hair='bob', hair_col=0x3a2416, cap_col=0x24160c, brows=38, brow_w=.0026, skin=1.06, laces=True,
                                        col=W({'HQ_Sweat': (.95, .78, .25), 'HQ_Chino': (.12, .2, .38), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.85, .85, .85)})),
    'ka_human_hq_beauty_advisor': dict(mix=FY, height=1.66, hair='long', hem_hair=1.4, hair_col=0x140c08, cap_col=0x0a0604, brows=38, brow_w=.0025, skin=1.08,
                                       outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                       bottom='skirt', skirt=(1.03, .45, .02, .02, 0, (.02, .02, .02)), hem=.985,
                                       col=W({'HQ_Sweat': (.02, .02, .02), 'HQ_Chino': (.02, .02, .02), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                              'HQ_Shirt': (.96, .95, .94)})),
    'ka_human_hq_ferry_captain': dict(mix={'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .5, 'macrodetails_caucasian-male-old': .2},
                                      height=1.74, outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, hat='cap', hat_col=0xf0f0ee,
                                      hair_col=0x4a4644, cap_col=0x3a3634, brows=50, skin=.94,
                                      col=W({'HQ_Sweat': (.01, .02, .07), 'HQ_Chino': (.01, .02, .07), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                             'HQ_Shirt': (.95, .95, .95), 'HQ_Tie': (.02, .02, .05)})),
    'ka_human_hq_pet_groomer': dict(mix=FY, height=1.63, hair='long', hem_hair=1.42, hair_col=0x5a3a20, cap_col=0x3a2412, brows=38, brow_w=.0026, skin=1.05, laces=True,
                                    col=W({'HQ_Sweat': (.15, .5, .45), 'HQ_Chino': (.03, .03, .03), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.8, .8, .8)})),
    'ka_human_hq_drummer': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .4}), height=1.78, laces=True,
                                hair_col=0x0a0806, cap_col=0x060404, brows=48, skin=.98,
                                col=W({'HQ_Sweat': (.02, .02, .02), 'HQ_Chino': (.35, .36, .38), 'HQ_Sneaker': (.85, .1, .08), 'HQ_Sole': (.9, .9, .9)})),
    'ka_human_hq_science_teacher': dict(mix=dict(MY, **{'macrodetails_asian-male-old': .25}), height=1.75, outfit='suit', tie=True, buttons=True, laces=False,
                                        dress_shoes=True, coat=.6, hair_col=0x1a1612, cap_col=0x100c0a, brows=46, skin=.98,
                                        col=W({'HQ_Sweat': (.93, .94, .95), 'HQ_Chino': (.12, .12, .14), 'HQ_Sneaker': (.04, .03, .03), 'HQ_Sole': (.03, .03, .03),
                                               'HQ_Shirt': (.6, .72, .88), 'HQ_Tie': (.08, .12, .3)})),
}
FACE = {
    'ka_human_hq_daycare_teacher': {'face_head_head-round': .5, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3, 'face_mouth_mouth-scale-horiz-incr': .15},
    'ka_human_hq_beauty_advisor': {'face_head_head-oval': .6, 'face_chin_chin-width-decr': .4, 'face_nose_nose-scale-horiz-decr': .25, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_ferry_captain': {'face_head_head-square': .5, 'face_chin_chin-prominent-incr': .25, 'face_nose_nose-scale-horiz-incr': .2},
    'ka_human_hq_pet_groomer': {'face_head_head-triangular': .35, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_drummer': {'face_head_head-oval': .4, 'face_chin_chin-prominent-incr': .2, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_science_teacher': {'face_head_head-square': .35, 'face_head_head-oval': .2, 'face_nose_nose-scale-vert-incr': .2, 'face_chin_chin-width-decr': .2},
}
for n, f in FACE.items():
    VARIANTS[n]['mix'] = dict(VARIANTS[n].get('mix') or __import__('mhbase').MIX, **f)

def make(name):
    def fn(rt):
        H3.CFG.clear(); H3.CFG.update(copy.deepcopy(BASE)); H3.CFG.update(copy.deepcopy(VARIANTS[name]))
        if H3.CFG.get('gray'):
            import a_human_hq4 as H4
            H3.CFG['card_tex'] = H4.gray_textures(); H3.CFG['cap_tex'] = 'hq_hair_streak_gray.jpg'
        H3.human_hq3(rt)
    fn.keep_origin = False
    return fn

ASSETS = {n: make(n) for n in VARIANTS}
if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
