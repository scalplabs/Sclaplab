"""HQ drama cast 9 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
taxi driver (grey zip jacket, navy cap), tarot reader (plum top, long black skirt, long hair), football player (navy
team top), dabang madam (red skirt suit, permed bob), toll-booth attendant (navy uniform with tie and cap) and
matchmaker (beige long-coat suit, skirt, bob).  Made for the newer walk-in sets (drivers' diner, tarot cafe, locker
room, dabang, toll plaza, matchmaking agency).  run: python3 a_human_hq14.py [name ...]"""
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
    'ka_human_hq_taxi_driver': dict(mix={'macrodetails_asian-male-young': .35, 'macrodetails_asian-male-old': .45, 'macrodetails_caucasian-male-old': .2,
                                         'macrodetails_universal-male-old-averagemuscle-maxweight': .3},
                                    height=1.71, zip=True, laces=True, hat='cap', hat_col=0x1a2a4a, hair_col=0x3a3634, cap_col=0x2a2624, brows=52, skin=.95,
                                    col=W({'HQ_Sweat': (.32, .33, .34), 'HQ_Chino': (.1, .09, .08), 'HQ_Sneaker': (.04, .035, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_tarot_reader': dict(mix=FY, height=1.64, hair='long', hem_hair=1.45, hair_col=0x0a0806, cap_col=0x060404, brows=40, brow_w=.0026, skin=1.04,
                                     laces=False, dress_shoes=True, bottom='skirt', skirt=(1.03, .3, .022, .02, 0, (.012, .008, .016)), hem=.985,
                                     col=W({'HQ_Sweat': (.09, .02, .08), 'HQ_Chino': (.03, .02, .04), 'HQ_Sneaker': (.03, .02, .03), 'HQ_Sole': (.02, .02, .02)})),
    'ka_human_hq_football_player': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .5}), height=1.82, laces=True,
                                        hair_col=0x0a0806, cap_col=0x060404, brows=50, skin=.97,
                                        col=W({'HQ_Sweat': (.008, .018, .14), 'HQ_Chino': (.85, .85, .85), 'HQ_Sneaker': (.85, .55, .05), 'HQ_Sole': (.05, .05, .05)})),
    'ka_human_hq_dabang_madam': dict(mix={'macrodetails_asian-female-young': .4, 'macrodetails_asian-female-old': .45, 'macrodetails_caucasian-female-old': .15,
                                          'macrodetails_universal-female-old-averagemuscle-maxweight': .3},
                                     height=1.6, hair='bob', hair_col=0x2a140c, cap_col=0x1a0c06, brows=36, brow_w=.0028, skin=1.02,
                                     outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                     bottom='skirt', skirt=(1.03, .42, .022, .02, 0, (.3, .01, .02)), hem=.985,
                                     col=W({'HQ_Sweat': (.3, .01, .02), 'HQ_Chino': (.3, .01, .02), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                            'HQ_Shirt': (.95, .9, .82)})),
    'ka_human_hq_toll_attendant': dict(mix=FY, height=1.64, hair='bob', hair_col=0x1a120c, cap_col=0x100a06, brows=38, brow_w=.0025, skin=1.05,
                                       outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, hat='cap', hat_col=0x0e1a3a,
                                       col=W({'HQ_Sweat': (.006, .012, .05), 'HQ_Chino': (.006, .012, .05), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                              'HQ_Shirt': (.92, .94, .96), 'HQ_Tie': (.45, .02, .04)})),
    'ka_human_hq_matchmaker': dict(mix=FY, height=1.66, hair='bob', hair_col=0x4a2a18, cap_col=0x2a180c, brows=38, brow_w=.0026, skin=1.06,
                                   outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True, coat=.56,
                                   bottom='skirt', skirt=(1.03, .5, .02, .04, 0, (.25, .17, .1)), hem=.985,
                                   col=W({'HQ_Sweat': (.42, .29, .17), 'HQ_Chino': (.25, .17, .1), 'HQ_Sneaker': (.3, .12, .1), 'HQ_Sole': (.1, .05, .04),
                                          'HQ_Shirt': (.96, .95, .93)})),
}
FACE = {
    'ka_human_hq_taxi_driver': {'face_head_head-square': .5, 'face_cheek_r-cheek-bones-incr': .25, 'face_cheek_l-cheek-bones-incr': .25, 'face_nose_nose-scale-horiz-incr': .25},
    'ka_human_hq_tarot_reader': {'face_head_head-oval': .6, 'face_eyes_r-eye-scale-incr': .25, 'face_eyes_l-eye-scale-incr': .25, 'face_chin_chin-width-decr': .35},
    'ka_human_hq_football_player': {'face_head_head-square': .4, 'face_chin_chin-prominent-incr': .25, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_dabang_madam': {'face_head_head-round': .55, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3, 'face_mouth_mouth-scale-horiz-incr': .2},
    'ka_human_hq_toll_attendant': {'face_head_head-oval': .5, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3, 'face_chin_chin-width-decr': .3},
    'ka_human_hq_matchmaker': {'face_head_head-triangular': .4, 'face_cheek_r-cheek-bones-incr': .35, 'face_cheek_l-cheek-bones-incr': .35, 'face_nose_nose-scale-horiz-decr': .2},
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
