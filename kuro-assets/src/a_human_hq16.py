"""HQ drama cast 11 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
hotel concierge (black suit, gold tie), immigration officer (navy uniform suit with tie and cap, bob), tennis player
(white top, white skirt and cap, long hair), sales manager (grey skirt suit, long hair), bellhop (burgundy jacket,
black tie, cap) and tourist woman (pink top, light jeans, bob).  Made for the newer walk-in sets (hotel lobby,
passport control, tennis court, model house, arrivals hall).  run: python3 a_human_hq16.py [name ...]"""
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
    'ka_human_hq_hotel_concierge': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .2}), height=1.79, outfit='suit', tie=True,
                                        buttons=True, laces=False, dress_shoes=True, hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=1.0,
                                        col=W({'HQ_Sweat': (.01, .01, .012), 'HQ_Chino': (.01, .01, .012), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                               'HQ_Shirt': (.95, .95, .95), 'HQ_Tie': (.45, .32, .08)})),
    'ka_human_hq_immigration_officer': dict(mix=FY, height=1.64, hair='bob', hair_col=0x120a06, cap_col=0x0a0604, brows=40, brow_w=.0025, skin=1.04,
                                            outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, hat='cap', hat_col=0x101a30,
                                            col=W({'HQ_Sweat': (.02, .04, .1), 'HQ_Chino': (.02, .04, .1), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                                   'HQ_Shirt': (.8, .86, .95), 'HQ_Tie': (.02, .03, .08)})),
    'ka_human_hq_tennis_player': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .1}), height=1.68, hair='long', hem_hair=1.45,
                                      hair_col=0x2a1a10, cap_col=0x1a100a, brows=38, brow_w=.0025, skin=1.02, laces=True, hat='cap', hat_col=0xf4f4f2,
                                      bottom='skirt', skirt=(.98, .72, .022, .05, .006, (.95, .95, .95)), hem=.96,
                                      col=W({'HQ_Sweat': (.95, .95, .95), 'HQ_Chino': (.95, .95, .95), 'HQ_Sneaker': (.95, .95, .95), 'HQ_Sole': (.9, .9, .9)})),
    'ka_human_hq_sales_manager': dict(mix=dict(FY, **{'macrodetails_asian-female-old': .15}), height=1.65, hair='long', hem_hair=1.38, hair_col=0x2a1a12, cap_col=0x1a100a,
                                      brows=38, brow_w=.0025, skin=1.06, outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                      bottom='skirt', skirt=(1.0, .45, .02, .02, 0, (.1, .1, .11)), hem=.98,
                                      col=W({'HQ_Sweat': (.1, .1, .11), 'HQ_Chino': (.1, .1, .11), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                             'HQ_Shirt': (.97, .95, .92)})),
    'ka_human_hq_bellhop': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .35}), height=1.74, outfit='suit', tie=True, buttons=True,
                                laces=False, dress_shoes=True, hat='cap', hat_col=0x6a0a14, hair_col=0x0c0a08, cap_col=0x080604, brows=44, skin=1.02,
                                col=W({'HQ_Sweat': (.2, .01, .025), 'HQ_Chino': (.03, .03, .04), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                       'HQ_Shirt': (.95, .95, .95), 'HQ_Tie': (.02, .02, .02)})),
    'ka_human_hq_tourist_woman': dict(mix=FY, height=1.62, hair='bob', hair_col=0x6a4226, cap_col=0x3a2412, brows=36, brow_w=.0025, skin=1.07, laces=True,
                                      col=W({'HQ_Sweat': (.95, .62, .7), 'HQ_Chino': (.55, .68, .85), 'HQ_Sneaker': (.95, .95, .93), 'HQ_Sole': (.9, .9, .9)})),
}
FACE = {
    'ka_human_hq_hotel_concierge': {'face_head_head-oval': .5, 'face_chin_chin-prominent-incr': .2, 'face_nose_nose-scale-vert-incr': .15},
    'ka_human_hq_immigration_officer': {'face_head_head-square': .3, 'face_chin_chin-width-decr': .2, 'face_eyes_r-eye-scale-incr': .1, 'face_eyes_l-eye-scale-incr': .1},
    'ka_human_hq_tennis_player': {'face_head_head-oval': .5, 'face_cheek_r-cheek-bones-incr': .25, 'face_cheek_l-cheek-bones-incr': .25, 'face_chin_chin-width-decr': .2},
    'ka_human_hq_sales_manager': {'face_head_head-triangular': .3, 'face_head_head-oval': .3, 'face_nose_nose-scale-horiz-decr': .2},
    'ka_human_hq_bellhop': {'face_head_head-round': .4, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_tourist_woman': {'face_head_head-round': .35, 'face_mouth_mouth-scale-horiz-incr': .15, 'face_nose_nose-scale-horiz-decr': .15},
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
