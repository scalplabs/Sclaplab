"""HQ drama cast 3 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
detective (beige trench coat over a dark suit), news anchor (red jacket, navy skirt, long hair), woman doctor (white coat,
bob), grandpa (older man, white hair, brown knit), K-pop idol (white jacket over black, bleached hair), housekeeper
(grey knit, apron).  run: python3 a_human_hq8.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_human_hq3 as H3
from kit import build
import copy

BASE = copy.deepcopy(H3.CFG)
FY = {'macrodetails_asian-female-young': .78, 'macrodetails_caucasian-female-young': .22,
      'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6, 'macrodetails_universal-female-young-averagemuscle-minweight': .25}
W = lambda c: {'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04), **c}
VARIANTS = {
    'ka_human_hq_detective': dict(mix={'macrodetails_asian-male-young': .6, 'macrodetails_asian-male-old': .15, 'macrodetails_caucasian-male-young': .25},
                                  height=1.79, outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, coat=.5, hair_col=0x1a1410, cap_col=0x14100c, brows=54, skin=.98,
                                  col=W({'HQ_Sweat': (.42, .32, .18), 'HQ_Chino': (.05, .05, .06), 'HQ_Sneaker': (.06, .035, .02), 'HQ_Sole': (.03, .02, .015),
                                         'HQ_Shirt': (.85, .85, .83), 'HQ_Tie': (.08, .06, .05)})),
    'ka_human_hq_anchor': dict(mix=FY, height=1.67, hair='long', hair_col=0x3a2a1e, cap_col=0x1e140e, brows=40, brow_w=.0026, skin=1.04,
                               outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                               bottom='skirt', skirt=(1.03, .56, .02, .0, 0, (.025, .03, .07)), hem=.985,
                               col=W({'HQ_Sweat': (.32, .008, .015), 'HQ_Chino': (.025, .03, .07), 'HQ_Sneaker': (.01, .01, .01), 'HQ_Sole': (.01, .01, .01),
                                      'HQ_Shirt': (.95, .93, .9)})),
    'ka_human_hq_doctor_woman': dict(mix=FY, height=1.64, hair='bob', hair_col=0x2a1e16, cap_col=0x1a1410, brows=40, brow_w=.0026, skin=1.03,
                                     outfit='suit', tie=False, buttons=True, laces=False, coat=.56,
                                     col=W({'HQ_Sweat': (.93, .93, .92), 'HQ_Chino': (.08, .09, .12), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .83),
                                            'HQ_Shirt': (.2, .3, .45)})),
    'ka_human_hq_grandpa': dict(mix={'macrodetails_asian-male-young': .1, 'macrodetails_asian-male-old': .7, 'macrodetails_caucasian-male-old': .2,
                                     'macrodetails_proportions_male-old-averagemuscle-averageweight-idealproportions': .4, 'macrodetails_universal-male-old-averagemuscle-maxweight': .05},
                                height=1.66, gray=True, hair_col=0xd8d6d2, cap_col=0xb8b6b2, brows=46, skin=.95, buttons=True, laces=False, dress_shoes=True,
                                col=W({'HQ_Sweat': (.3, .2, .12), 'HQ_Chino': (.16, .15, .13), 'HQ_Sneaker': (.05, .04, .03), 'HQ_Sole': (.03, .025, .02)})),
    'ka_human_hq_idol': dict(mix={'macrodetails_asian-male-young': .85, 'macrodetails_caucasian-male-young': .15, 'macrodetails_universal-male-young-averagemuscle-minweight': .4},
                             height=1.8, outfit='suit', tie=False, buttons=True, laces=True, gray=True, hair_col=0xd8c090, cap_col=0x9a8058, brows=44, skin=1.06,
                             col=W({'HQ_Sweat': (.92, .92, .93), 'HQ_Chino': (.01, .01, .012), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.9, .9, .88),
                                    'HQ_Shirt': (.01, .01, .012)})),
    'ka_human_hq_housekeeper': dict(mix={'macrodetails_asian-female-young': .3, 'macrodetails_asian-female-old': .55, 'macrodetails_caucasian-female-old': .15,
                                         'macrodetails_universal-female-old-averagemuscle-maxweight': .3},
                                    height=1.57, hair='bob', hair_col=0x4a3a2e, cap_col=0x2a2018, brows=36, brow_w=.0026, skin=.98, laces=False, dress_shoes=True,
                                    apron=(1.05, .55, .03, .02, 0, (.55, .62, .7)),
                                    col=W({'HQ_Sweat': (.2, .17, .14), 'HQ_Chino': (.07, .07, .08), 'HQ_Sneaker': (.05, .05, .05), 'HQ_Sole': (.04, .04, .04)})),
}
FACE = {
    'ka_human_hq_detective': {'face_head_head-square': .55, 'face_chin_chin-prominent-incr': .4, 'face_cheek_r-cheek-bones-incr': .4, 'face_cheek_l-cheek-bones-incr': .4,
                              'face_eyebrows_eyebrows-trans-down': .4},
    'ka_human_hq_anchor': {'face_head_head-oval': .55, 'face_chin_chin-width-decr': .3, 'face_eyes_r-eye-scale-incr': .25, 'face_eyes_l-eye-scale-incr': .25,
                           'face_mouth_mouth-scale-horiz-incr': .2},
    'ka_human_hq_doctor_woman': {'face_head_head-oval': .5, 'face_nose_nose-scale-vert-incr': .3, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_grandpa': {'face_head_head-fat-decr': .4, 'face_nose_nose-scale-horiz-incr': .4, 'face_cheek_r-cheek-bones-incr': .5, 'face_cheek_l-cheek-bones-incr': .5,
                            'face_eyes_r-eye-scale-decr': .25, 'face_eyes_l-eye-scale-decr': .25},
    'ka_human_hq_idol': {'face_head_head-oval': .7, 'face_chin_chin-width-decr': .5, 'face_nose_nose-scale-horiz-decr': .4, 'face_eyes_r-eye-scale-incr': .3,
                         'face_eyes_l-eye-scale-incr': .3, 'face_head_head-fat-decr': .5},
    'ka_human_hq_housekeeper': {'face_head_head-round': .6, 'face_head_head-fat-incr': .3, 'face_nose_nose-scale-horiz-incr': .3},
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
