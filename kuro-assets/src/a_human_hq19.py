"""HQ drama cast 14 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
baseball player (cap, white uniform), umpire (cap, navy top, grey trousers), physiotherapist (bob hair, white top,
navy trousers), wedding guest (long hair, pink top and long skirt), video shop owner (older, brown top, beige
trousers) and boat attendant (cap, orange top, navy trousers).  Made for the newer sets (ballpark, rehab gym, garden
wedding, video rental, swan lake).  run: python3 a_human_hq19.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_human_hq3 as H3
from kit import build
import copy

BASE = copy.deepcopy(H3.CFG)
FY = {'macrodetails_asian-female-young': .78, 'macrodetails_caucasian-female-young': .22,
      'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6, 'macrodetails_universal-female-young-averagemuscle-minweight': .25}
import mhbase
MY = dict(mhbase.MIX, **{'macrodetails_asian-male-young': .8, 'macrodetails_caucasian-male-young': .2})
W = lambda c: {'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04), **c}
VARIANTS = {
    'ka_human_hq_baseball_player': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .35}), height=1.83, laces=True, hat='cap', hat_col=0x1a3a8a,
                                        hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.92,
                                        col=W({'HQ_Sweat': (.92, .92, .9), 'HQ_Chino': (.9, .9, .88), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_umpire': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .5, 'macrodetails_asian-male-old': .3, 'macrodetails_caucasian-male-young': .2,
                                                        'macrodetails_universal-male-young-averagemuscle-maxweight': .3}), height=1.76, laces=True, hat='cap', hat_col=0x0a0a14,
                               hair_col=0x1a1816, cap_col=0x100e0c, brows=50, skin=.95,
                               col=W({'HQ_Sweat': (.03, .04, .1), 'HQ_Chino': (.3, .3, .32), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02)})),
    'ka_human_hq_physio': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .2}), height=1.65, hair='bob',
                               hair_col=0x1a0e08, cap_col=0x100604, brows=36, brow_w=.0024, skin=1.04, laces=True,
                               col=W({'HQ_Sweat': (.94, .94, .94), 'HQ_Chino': (.03, .05, .12), 'HQ_Sneaker': (.95, .95, .95), 'HQ_Sole': (.9, .9, .9)})),
    'ka_human_hq_wedding_guest': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .3}), height=1.63, hair='long', hem_hair=1.38,
                                      hair_col=0x2a1810, cap_col=0x1a0a06, brows=36, brow_w=.0024, skin=1.06, laces=False,
                                      bottom='skirt', skirt=(.98, .3, .025, .05, 0, (.85, .6, .65)),
                                      col=W({'HQ_Sweat': (.85, .6, .65), 'HQ_Chino': (.85, .6, .65), 'HQ_Sneaker': (.9, .85, .8), 'HQ_Sole': (.8, .75, .7)})),
    'ka_human_hq_video_owner': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .5, 'macrodetails_caucasian-male-old': .2,
                                                             'macrodetails_universal-male-young-averagemuscle-maxweight': .25}), height=1.7, laces=False,
                                    hair_col=0x2a2624, cap_col=0x1a1816, brows=50, skin=.92,
                                    col=W({'HQ_Sweat': (.3, .2, .12), 'HQ_Chino': (.55, .48, .35), 'HQ_Sneaker': (.08, .06, .05), 'HQ_Sole': (.06, .05, .04)})),
    'ka_human_hq_boat_attendant': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .15}), height=1.75, laces=True, hat='cap', hat_col=0xf0f0ec,
                                       hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=.9,
                                       col=W({'HQ_Sweat': (.85, .3, .03), 'HQ_Chino': (.03, .05, .12), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .85)})),
}
FACE = {
    'ka_human_hq_baseball_player': {'face_head_head-square': .4, 'face_chin_chin-prominent-incr': .25},
    'ka_human_hq_umpire': {'face_head_head-round': .45, 'face_nose_nose-scale-horiz-incr': .25},
    'ka_human_hq_physio': {'face_head_head-oval': .45, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_wedding_guest': {'face_head_head-oval': .55, 'face_chin_chin-width-decr': .35, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_video_owner': {'face_head_head-square': .4, 'face_cheek_r-cheek-bones-incr': .25, 'face_cheek_l-cheek-bones-incr': .25, 'face_nose_nose-scale-vert-incr': .2},
    'ka_human_hq_boat_attendant': {'face_head_head-oval': .4, 'face_nose_nose-scale-horiz-decr': .15},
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
