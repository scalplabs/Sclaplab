"""HQ drama cast 2 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
group chairman (older man, silver hair, navy suit and burgundy tie), executive secretary (black skirt suit, dark bob),
bodyguard (tall, heavy build, black suit and black tie), groom (black tuxedo, black tie), bride (white floor-length gown,
long hair), prisoner (blue-grey uniform).  run: python3 a_human_hq7.py [name ...]"""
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
    'ka_human_hq_chairman': dict(mix={'macrodetails_asian-male-young': .25, 'macrodetails_asian-male-old': .5, 'macrodetails_caucasian-male-old': .25,
                                      'macrodetails_proportions_male-old-averagemuscle-averageweight-idealproportions': .45, 'macrodetails_universal-male-old-averagemuscle-maxweight': .3},
                                 height=1.72, outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, gray=True, hair_col=0xc8c6c2, cap_col=0xa8a6a2, brows=48, skin=.97,
                                 col=W({'HQ_Sweat': (.006, .009, .024), 'HQ_Chino': (.006, .009, .024), 'HQ_Sneaker': (.012, .01, .008), 'HQ_Sole': (.02, .015, .012),
                                        'HQ_Shirt': (.92, .92, .93), 'HQ_Tie': (.28, .02, .05)})),
    'ka_human_hq_secretary': dict(mix=FY, height=1.66, hair='bob', hair_col=0x1a1410, cap_col=0x100c0a, brows=40, brow_w=.0026, skin=1.03,
                                  outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                  bottom='skirt', skirt=(1.03, .55, .02, .0, 0, (.012, .012, .014)), hem=.985,
                                  col=W({'HQ_Sweat': (.012, .012, .014), 'HQ_Chino': (.012, .012, .014), 'HQ_Sneaker': (.01, .01, .01), 'HQ_Sole': (.01, .01, .01),
                                         'HQ_Shirt': (.95, .95, .96)})),
    'ka_human_hq_bodyguard': dict(mix={'macrodetails_asian-male-young': .7, 'macrodetails_caucasian-male-young': .3,
                                       'macrodetails_universal-male-young-maxmuscle-averageweight': .8, 'macrodetails_universal-male-young-averagemuscle-maxweight': .2},
                                  height=1.88, outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, hair_col=0x0c0a08, cap_col=0x0c0a08, brows=54, skin=.98,
                                  col=W({'HQ_Sweat': (.006, .006, .007), 'HQ_Chino': (.006, .006, .007), 'HQ_Sneaker': (.005, .005, .005), 'HQ_Sole': (.01, .01, .01),
                                         'HQ_Shirt': (.93, .93, .94), 'HQ_Tie': (.006, .006, .007)})),
    'ka_human_hq_groom': dict(height=1.8, outfit='suit', tie=True, buttons=True, laces=False, dress_shoes=True, skin=1.02,
                              col=W({'HQ_Sweat': (.006, .006, .008), 'HQ_Chino': (.006, .006, .008), 'HQ_Sneaker': (.004, .004, .004), 'HQ_Sole': (.01, .01, .01),
                                     'HQ_Shirt': (.96, .96, .97), 'HQ_Tie': (.004, .004, .005)})),
    'ka_human_hq_bride': dict(mix=FY, height=1.64, hair='long', hair_col=0x3a281e, cap_col=0x1e140e, brows=38, brow_w=.0025, skin=1.05,
                              buttons=False, laces=False, dress_shoes=True,
                              bottom='skirt', skirt=(1.03, .04, .03, .34, 0, (.97, .96, .94)), hem=.985,
                              col=W({'HQ_Sweat': (.97, .96, .94), 'HQ_Chino': (.97, .96, .94), 'HQ_Sneaker': (.95, .94, .92), 'HQ_Sole': (.9, .9, .88)})),
    'ka_human_hq_prisoner': dict(mix={'macrodetails_asian-male-young': .7, 'macrodetails_caucasian-male-young': .3, 'macrodetails_universal-male-young-averagemuscle-minweight': .35},
                                 height=1.75, laces=True, buttons=True, hair_col=0x14100c, cap_col=0x14100c, brows=48, skin=.96,
                                 col=W({'HQ_Sweat': (.16, .24, .34), 'HQ_Chino': (.16, .24, .34), 'HQ_Sneaker': (.85, .85, .83), 'HQ_Sole': (.6, .6, .58)})),
}
FACE = {
    'ka_human_hq_chairman': {'face_head_head-square': .5, 'face_chin_chin-prominent-incr': .35, 'face_nose_nose-scale-horiz-incr': .3, 'face_head_head-fat-incr': .3,
                             'face_eyebrows_eyebrows-trans-down': .4},
    'ka_human_hq_secretary': {'face_head_head-oval': .6, 'face_chin_chin-width-decr': .35, 'face_nose_nose-scale-horiz-decr': .3, 'face_cheek_r-cheek-bones-incr': .3,
                              'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_bodyguard': {'face_head_head-square': .8, 'face_chin_chin-width-incr': .6, 'face_nose_nose-scale-horiz-incr': .4, 'face_eyebrows_eyebrows-trans-down': .5},
    'ka_human_hq_groom': {'face_head_head-oval': .6, 'face_chin_chin-prominent-incr': .3, 'face_nose_nose-scale-vert-incr': .3, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_bride': {'face_head_head-oval': .55, 'face_chin_chin-width-decr': .4, 'face_eyes_r-eye-scale-incr': .35, 'face_eyes_l-eye-scale-incr': .35,
                          'face_mouth_mouth-lowerlip-volume-incr': .3},
    'ka_human_hq_prisoner': {'face_head_head-fat-decr': .5, 'face_cheek_r-cheek-bones-incr': .5, 'face_cheek_l-cheek-bones-incr': .5, 'face_eyes_r-eye-scale-decr': .2, 'face_eyes_l-eye-scale-decr': .2},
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
