"""HQ drama cast on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton and 10 clips as ka_human_hq):
middle-school boy and girl in PE tracksuits, chaebol heir (cream suit, open collar), gangster boss (black suit, no tie, heavy build),
rich madam (camel long skirt suit, pearl-gray bob), young mother (knit + apron).  run: python3 a_human_hq6.py [name ...]"""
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
    'ka_human_hq_teen_boy': dict(mix={'macrodetails_asian-male-young': .5, 'macrodetails_asian-male-child': .35, 'macrodetails_caucasian-male-young': .15},
                                 height=1.66, laces=True, zip=True, brows=40, skin=1.03,
                                 col=W({'HQ_Sweat': (.02, .05, .16), 'HQ_Chino': (.02, .05, .16), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.9, .9, .88)})),
    'ka_human_hq_teen_girl': dict(mix={'macrodetails_asian-female-young': .38, 'macrodetails_asian-female-child': .32, 'macrodetails_asian-male-child': .18, 'macrodetails_caucasian-female-young': .12},
                                  height=1.58, hair='bob', hair_col=0x2a1e18, cap_col=0x1a1410, brows=36, brow_w=.0025, skin=1.04, laces=True, zip=True,
                                  col=W({'HQ_Sweat': (.3, .03, .06), 'HQ_Chino': (.3, .03, .06), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.9, .9, .88)})),
    'ka_human_hq_chaebol': dict(height=1.82, outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True, skin=1.02,
                                col=W({'HQ_Sweat': (.72, .66, .55), 'HQ_Chino': (.72, .66, .55), 'HQ_Sneaker': (.18, .09, .04), 'HQ_Sole': (.05, .03, .02),
                                       'HQ_Shirt': (.02, .02, .025)})),
    'ka_human_hq_gangster': dict(mix={'macrodetails_asian-male-young': .6, 'macrodetails_asian-male-old': .15, 'macrodetails_caucasian-male-young': .25,
                                      'macrodetails_universal-male-young-maxmuscle-averageweight': .7, 'macrodetails_universal-male-young-averagemuscle-maxweight': .35},
                                 height=1.84, outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True, hair_col=0x0e0c0a, cap_col=0x0e0c0a, brows=56, skin=.97,
                                 col=W({'HQ_Sweat': (.008, .008, .009), 'HQ_Chino': (.008, .008, .009), 'HQ_Sneaker': (.006, .006, .006), 'HQ_Sole': (.01, .01, .01),
                                        'HQ_Shirt': (.92, .92, .93)})),
    'ka_human_hq_madam': dict(mix={'macrodetails_asian-female-young': .55, 'macrodetails_asian-female-old': .3, 'macrodetails_caucasian-female-young': .15,
                                   'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .5},
                              height=1.63, hair='bob', gray=True, hair_col=0x7a4a28, cap_col=0x5a3820, brows=38, brow_w=.0026, skin=1.0,
                              outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                              bottom='skirt', skirt=(1.03, .36, .022, .02, 0, (.5, .36, .2)), hem=.985,
                              col=W({'HQ_Sweat': (.5, .36, .2), 'HQ_Chino': (.5, .36, .2), 'HQ_Sneaker': (.02, .015, .012), 'HQ_Sole': (.02, .015, .012),
                                     'HQ_Shirt': (.9, .88, .84)})),
    'ka_human_hq_young_mom': dict(mix=FY, height=1.62, hair='long', hair_col=0x4a3224, cap_col=0x241812, brows=40, brow_w=.0026, skin=1.03, laces=True,
                                  apron=(1.05, .58, .03, .02, 0, (.62, .5, .38)),
                                  col=W({'HQ_Sweat': (.7, .64, .54), 'HQ_Chino': (.06, .08, .14), 'HQ_Sneaker': (.85, .84, .82), 'HQ_Sole': (.6, .58, .55)})),
}

F = lambda **k: {'face_' + a.replace('__', '_').replace('_', '-', 0): v for a, v in k.items()}
FACE = {
    'ka_human_hq_teen_boy': {'face_head_head-round': .45, 'face_nose_nose-scale-horiz-decr': .35, 'face_eyes_r-eye-scale-incr': .25, 'face_eyes_l-eye-scale-incr': .25},
    'ka_human_hq_teen_girl': {'face_head_head-oval': .5, 'face_chin_chin-width-decr': .45, 'face_eyes_r-eye-scale-incr': .4, 'face_eyes_l-eye-scale-incr': .4, 'face_nose_nose-scale-horiz-decr': .3},
    'ka_human_hq_chaebol': {'face_head_head-oval': .7, 'face_chin_chin-prominent-incr': .45, 'face_nose_nose-scale-vert-incr': .45, 'face_nose_nose-hump-incr': .35, 'face_head_head-fat-decr': .4},
    'ka_human_hq_gangster': {'face_head_head-square': .9, 'face_chin_chin-width-incr': .7, 'face_nose_nose-scale-horiz-incr': .55, 'face_head_head-fat-incr': .35,
                             'face_cheek_r-cheek-bones-incr': .6, 'face_cheek_l-cheek-bones-incr': .6, 'face_nose_nose-point-width-incr': .4},
    'ka_human_hq_madam': {'face_head_head-triangular': .45, 'face_cheek_r-cheek-bones-incr': .5, 'face_cheek_l-cheek-bones-incr': .5, 'face_mouth_mouth-scale-horiz-incr': .2,
                          'face_eyebrows_eyebrows-trans-up': .5, 'face_chin_chin-prominent-incr': .3},
    'ka_human_hq_young_mom': {'face_head_head-round': .55, 'face_mouth_mouth-lowerlip-volume-incr': .4, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3,
                              'face_eyes_r-eye-height2-incr': .3, 'face_eyes_l-eye-height2-incr': .3},
}
for n, f in FACE.items():
    VARIANTS[n]['mix'] = dict(VARIANTS[n].get('mix') or __import__('mhbase').MIX, **f)

EXPR = os.environ.get('HQ_EXPR', '1') == '1'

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
