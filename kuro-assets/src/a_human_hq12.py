"""HQ drama cast 7 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
police officer woman (navy uniform, cap, tie), airline pilot (navy suit, cap, tie), CEO woman (white trouser suit,
long hair), chef woman (whites, chef hat, apron), gym trainer (black zip jacket, cap), fitness woman (teal zip
jacket, long hair).  run: python3 a_human_hq12.py [name ...]"""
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
    'ka_human_hq_police_woman': dict(mix=FY, height=1.66, hair='bob', hair_col=0x1a120c, cap_col=0x100a06, brows=40, brow_w=.0026, skin=1.03,
                                     outfit='suit', tie=True, buttons=True, laces=False, hat='police', dress_shoes=True,
                                     col=W({'HQ_Sweat': (.012, .02, .05), 'HQ_Chino': (.012, .02, .05), 'HQ_Sneaker': (.006, .006, .006), 'HQ_Sole': (.01, .008, .006),
                                            'HQ_Shirt': (.6, .72, .86), 'HQ_Tie': (.01, .015, .04)})),
    'ka_human_hq_pilot': dict(mix={'macrodetails_asian-male-young': .7, 'macrodetails_caucasian-male-young': .3},
                              height=1.8, outfit='suit', tie=True, buttons=True, laces=False, hat='police', dress_shoes=True, hair_col=0x14100c, cap_col=0x0e0a08, brows=52, skin=.99,
                              col=W({'HQ_Sweat': (.006, .008, .02), 'HQ_Chino': (.006, .008, .02), 'HQ_Sneaker': (.006, .006, .006), 'HQ_Sole': (.01, .008, .006),
                                     'HQ_Shirt': (.92, .92, .92), 'HQ_Tie': (.006, .008, .02)})),
    'ka_human_hq_ceo_woman': dict(mix=FY, height=1.69, hair='long', hair_col=0x2a1a10, cap_col=0x160e08, brows=42, brow_w=.0026, skin=1.04,
                                  outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                  col=W({'HQ_Sweat': (.82, .8, .76), 'HQ_Chino': (.8, .78, .74), 'HQ_Sneaker': (.55, .42, .3), 'HQ_Sole': (.3, .22, .14),
                                         'HQ_Shirt': (.02, .02, .025)})),
    'ka_human_hq_chef_woman': dict(mix=FY, height=1.62, hair='bob', hair_col=0x1e140c, cap_col=0x120c08, brows=40, brow_w=.0026, skin=1.03,
                                   buttons=True, laces=False, dress_shoes=True, hat='chef', apron=(1.02, .52, .03, .02, 0, (.9, .9, .88)),
                                   col=W({'HQ_Sweat': (.9, .9, .9), 'HQ_Chino': (.015, .015, .017), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012)})),
    'ka_human_hq_trainer': dict(mix={'macrodetails_asian-male-young': .8, 'macrodetails_caucasian-male-young': .2, 'macrodetails_universal-male-young-maxmuscle-averageweight': .5},
                                height=1.81, zip=True, hat='cap', hat_col=0x0a0a0a, laces=True, hair_col=0x0c0a08, cap_col=0x080604, brows=54, skin=.97,
                                col=W({'HQ_Sweat': (.004, .004, .005), 'HQ_Chino': (.004, .004, .005), 'HQ_Sneaker': (.85, .85, .84), 'HQ_Sole': (.8, .8, .78)})),
    'ka_human_hq_fitness_woman': dict(mix=FY, height=1.65, hair='long', hair_col=0x2a1a10, cap_col=0x160e08, brows=38, brow_w=.0025, skin=1.05,
                                      zip=True, laces=True,
                                      col=W({'HQ_Sweat': (.02, .22, .2), 'HQ_Chino': (.004, .004, .005), 'HQ_Sneaker': (.88, .88, .87), 'HQ_Sole': (.82, .82, .8)})),
}
FACE = {
    'ka_human_hq_police_woman': {'face_head_head-oval': .5, 'face_chin_chin-width-decr': .3, 'face_eyebrows_eyebrows-trans-down': .2},
    'ka_human_hq_pilot': {'face_head_head-square': .4, 'face_chin_chin-prominent-incr': .3, 'face_nose_nose-scale-vert-incr': .2},
    'ka_human_hq_ceo_woman': {'face_head_head-oval': .7, 'face_cheek_r-cheek-bones-incr': .4, 'face_cheek_l-cheek-bones-incr': .4, 'face_nose_nose-scale-horiz-decr': .3},
    'ka_human_hq_chef_woman': {'face_head_head-round': .5, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_trainer': {'face_head_head-square': .6, 'face_chin_chin-prominent-incr': .4, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_fitness_woman': {'face_head_head-oval': .5, 'face_chin_chin-width-decr': .4, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3},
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
