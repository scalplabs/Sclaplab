"""HQ drama cast 4 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
soldier (olive fatigues, patrol cap, black boots), college student (long hair, beige knit, jeans), barista (black tee,
brown apron), woman lawyer (charcoal suit and skirt, long hair), flight attendant (navy suit and skirt, bob), street
guy (black cap, grey hoodie, black jeans).  run: python3 a_human_hq9.py [name ...]"""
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
    'ka_human_hq_soldier': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .25}), height=1.77, hat='cap', hat_col=0x3e4a2e,
                                buttons=True, laces=True, dress_shoes=False, hair_col=0x14100c, cap_col=0x0e0a08, brows=52, skin=.97,
                                col=W({'HQ_Sweat': (.07, .09, .045), 'HQ_Chino': (.06, .075, .04), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.01, .01, .01)})),
    'ka_human_hq_college_woman': dict(mix=FY, height=1.63, hair='long', hair_col=0x2e2016, cap_col=0x1a120c, brows=40, brow_w=.0026, skin=1.05,
                                      laces=True, col=W({'HQ_Sweat': (.55, .42, .28), 'HQ_Chino': (.06, .1, .2), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .83)})),
    'ka_human_hq_barista': dict(mix=MY, height=1.75, hair_col=0x2a1e14, cap_col=0x16100a, brows=48, skin=1.0, laces=True,
                                apron=(1.1, .5, .03, .02, 0, (.12, .06, .025)),
                                col=W({'HQ_Sweat': (.012, .012, .014), 'HQ_Chino': (.03, .03, .035), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.9, .9, .88)})),
    'ka_human_hq_lawyer_woman': dict(mix=FY, height=1.68, hair='long', hair_col=0x1a120c, cap_col=0x100a06, brows=42, brow_w=.0026, skin=1.02,
                                     outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                     bottom='skirt', skirt=(1.03, .55, .02, .0, 0, (.03, .03, .035)), hem=.985,
                                     col=W({'HQ_Sweat': (.03, .03, .035), 'HQ_Chino': (.03, .03, .035), 'HQ_Sneaker': (.008, .008, .008), 'HQ_Sole': (.008, .008, .008),
                                            'HQ_Shirt': (.92, .92, .92)})),
    'ka_human_hq_flight_attendant': dict(mix=FY, height=1.68, hair='bob', hair_col=0x1a120c, cap_col=0x100a06, brows=40, brow_w=.0026, skin=1.05,
                                         outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                         bottom='skirt', skirt=(1.03, .58, .02, .0, 0, (.006, .009, .03)), hem=.985,
                                         col=W({'HQ_Sweat': (.006, .009, .03), 'HQ_Chino': (.006, .009, .03), 'HQ_Sneaker': (.008, .008, .008), 'HQ_Sole': (.008, .008, .008),
                                                'HQ_Shirt': (.6, .1, .08)})),
    'ka_human_hq_street_guy': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .3}), height=1.8, hat='cap', hat_col=0x0c0c0e,
                                   hood=True, laces=True, hair_col=0x14100c, cap_col=0x0e0a08, brows=50, skin=1.0,
                                   col=W({'HQ_Sweat': (.18, .18, .19), 'HQ_Chino': (.012, .012, .014), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .83)})),
}
FACE = {
    'ka_human_hq_soldier': {'face_head_head-square': .5, 'face_chin_chin-prominent-incr': .3, 'face_eyebrows_eyebrows-trans-down': .3},
    'ka_human_hq_college_woman': {'face_head_head-round': .4, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3, 'face_chin_chin-width-decr': .3},
    'ka_human_hq_barista': {'face_head_head-oval': .5, 'face_nose_nose-scale-horiz-decr': .3, 'face_chin_chin-width-decr': .3},
    'ka_human_hq_lawyer_woman': {'face_head_head-oval': .6, 'face_cheek_r-cheek-bones-incr': .4, 'face_cheek_l-cheek-bones-incr': .4, 'face_nose_nose-scale-vert-incr': .3},
    'ka_human_hq_flight_attendant': {'face_head_head-oval': .6, 'face_eyes_r-eye-scale-incr': .25, 'face_eyes_l-eye-scale-incr': .25, 'face_mouth_mouth-scale-horiz-incr': .2},
    'ka_human_hq_street_guy': {'face_head_head-oval': .4, 'face_head_head-fat-decr': .4, 'face_chin_chin-width-decr': .4},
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
