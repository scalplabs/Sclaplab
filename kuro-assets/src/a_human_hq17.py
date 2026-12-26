"""HQ drama cast 12 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
paramedic (red-orange top, navy trousers, cap), fisherman (mustard top, navy trousers, cap, older), ski instructor
(red top, black trousers, cap, long hair), bartender (black suit, white shirt, burgundy tie), idol boy (white stage
suit over black) and idol girl (pastel pink top and pleated skirt, long hair).  Made for the newer sets
(crash scene, fishing boat, ski lodge, infinity pool bar, fan sign, idol dorm).  run: python3 a_human_hq17.py [name ...]"""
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
    'ka_human_hq_paramedic': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .3}), height=1.77, laces=True, hat='cap', hat_col=0x1a2a4a,
                                  hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=.98,
                                  col=W({'HQ_Sweat': (.55, .12, .03), 'HQ_Chino': (.04, .06, .12), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_fisherman': dict(mix={'macrodetails_asian-male-young': .35, 'macrodetails_asian-male-old': .45, 'macrodetails_caucasian-male-old': .2}, height=1.72,
                                  laces=True, hat='cap', hat_col=0x2a3a2a, hair_col=0x2a2624, cap_col=0x1a1816, brows=50, skin=.88,
                                  col=W({'HQ_Sweat': (.7, .5, .05), 'HQ_Chino': (.05, .07, .12), 'HQ_Sneaker': (.08, .08, .08), 'HQ_Sole': (.05, .05, .05)})),
    'ka_human_hq_ski_instructor': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .15}), height=1.68, hair='long', hem_hair=1.42,
                                       hair_col=0x1a100a, cap_col=0x100a06, brows=38, brow_w=.0025, skin=1.03, laces=True, hat='cap', hat_col=0x1a1a1a,
                                       col=W({'HQ_Sweat': (.6, .03, .03), 'HQ_Chino': (.02, .02, .025), 'HQ_Sneaker': (.04, .04, .05), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_bartender': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .25}), height=1.8, outfit='suit', tie=True, buttons=True,
                                  laces=False, dress_shoes=True, hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=1.0,
                                  col=W({'HQ_Sweat': (.015, .015, .02), 'HQ_Chino': (.015, .015, .02), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02),
                                         'HQ_Shirt': (.96, .96, .96), 'HQ_Tie': (.3, .02, .05)})),
    'ka_human_hq_idol_boy': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .45}), height=1.8, outfit='suit', tie=False, buttons=True,
                                 laces=True, hair_col=0xa8a0b8, cap_col=0x7a7088, brows=44, skin=1.08,
                                 col=W({'HQ_Sweat': (.92, .92, .94), 'HQ_Chino': (.92, .92, .94), 'HQ_Sneaker': (.95, .95, .95), 'HQ_Sole': (.9, .9, .9),
                                        'HQ_Shirt': (.02, .02, .03)})),
    'ka_human_hq_idol_girl': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .3}), height=1.65, hair='long', hem_hair=1.4,
                                  hair_col=0x4a1a2a, cap_col=0x2a0a14, brows=36, brow_w=.0024, skin=1.1, laces=True,
                                  bottom='skirt', skirt=(.98, .72, .022, .06, .008, (.85, .55, .7)), hem=.96,
                                  col=W({'HQ_Sweat': (.95, .85, .9), 'HQ_Chino': (.95, .85, .9), 'HQ_Sneaker': (.95, .95, .95), 'HQ_Sole': (.9, .9, .9)})),
}
FACE = {
    'ka_human_hq_paramedic': {'face_head_head-square': .4, 'face_chin_chin-prominent-incr': .2},
    'ka_human_hq_fisherman': {'face_head_head-square': .5, 'face_nose_nose-scale-horiz-incr': .25, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_ski_instructor': {'face_head_head-oval': .5, 'face_chin_chin-width-decr': .3, 'face_eyes_r-eye-scale-incr': .15, 'face_eyes_l-eye-scale-incr': .15},
    'ka_human_hq_bartender': {'face_head_head-oval': .45, 'face_cheek_r-cheek-bones-incr': .25, 'face_cheek_l-cheek-bones-incr': .25},
    'ka_human_hq_idol_boy': {'face_head_head-oval': .6, 'face_chin_chin-width-decr': .35, 'face_nose_nose-scale-horiz-decr': .2},
    'ka_human_hq_idol_girl': {'face_head_head-oval': .55, 'face_chin_chin-width-decr': .4, 'face_eyes_r-eye-scale-incr': .25, 'face_eyes_l-eye-scale-incr': .25},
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
