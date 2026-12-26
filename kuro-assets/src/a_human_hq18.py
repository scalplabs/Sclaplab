"""HQ drama cast 13 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
film director (black cap, navy top, khaki trousers, older), radiographer (bob hair, light blue scrubs), range
instructor (police cap, navy top and trousers), office manager (bob hair, beige top, black skirt, middle-aged), parcel
courier (cap, brown top, black trousers) and stage manager (long hair, all black).  Made for the newer sets
(film stage, MRI suite, shooting range, police lineup, subway exit, apartment balcony).  run: python3 a_human_hq18.py [name ...]"""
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
    'ka_human_hq_film_director': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .5, 'macrodetails_asian-male-old': .3, 'macrodetails_caucasian-male-young': .2}), height=1.75, laces=True, hat='cap', hat_col=0x0a0a0a,
                                      hair_col=0x1a1816, cap_col=0x100e0c, brows=50, skin=.95,
                                      col=W({'HQ_Sweat': (.03, .05, .1), 'HQ_Chino': (.35, .3, .2), 'HQ_Sneaker': (.1, .08, .06), 'HQ_Sole': (.6, .55, .45)})),
    'ka_human_hq_radiographer': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .2}), height=1.64, hair='bob',
                                     hair_col=0x140c08, cap_col=0x0c0604, brows=36, brow_w=.0024, skin=1.06, laces=True,
                                     col=W({'HQ_Sweat': (.35, .55, .75), 'HQ_Chino': (.35, .55, .75), 'HQ_Sneaker': (.95, .95, .95), 'HQ_Sole': (.9, .9, .9)})),
    'ka_human_hq_range_instructor': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .1}), height=1.79, laces=True, hat='police',
                                         hair_col=0x0c0a08, cap_col=0x080604, brows=50, skin=.96,
                                         col=W({'HQ_Sweat': (.03, .05, .12), 'HQ_Chino': (.03, .05, .12), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02)})),
    'ka_human_hq_office_manager': dict(mix={'macrodetails_asian-female-young': .45, 'macrodetails_asian-female-old': .35, 'macrodetails_caucasian-female-young': .2,
                                            'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .5}, height=1.6, hair='bob',
                                       hair_col=0x2a1810, cap_col=0x1a0c08, brows=36, brow_w=.0024, skin=1.0, laces=False,
                                       bottom='skirt', skirt=(.98, .55, .02, .03, 0, (.03, .03, .035)),
                                       col=W({'HQ_Sweat': (.75, .65, .5), 'HQ_Chino': (.03, .03, .035), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_courier': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .15}), height=1.74, laces=True, hat='cap', hat_col=0x5a3a1a,
                                hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.92,
                                col=W({'HQ_Sweat': (.4, .25, .1), 'HQ_Chino': (.02, .02, .025), 'HQ_Sneaker': (.08, .08, .08), 'HQ_Sole': (.85, .85, .85)})),
    'ka_human_hq_stage_manager': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .25}), height=1.67, hair='long', hem_hair=1.35,
                                      hair_col=0x0c0806, cap_col=0x080402, brows=38, brow_w=.0025, skin=1.02, laces=True,
                                      col=W({'HQ_Sweat': (.02, .02, .022), 'HQ_Chino': (.02, .02, .022), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.85, .85, .85)})),
}
FACE = {
    'ka_human_hq_film_director': {'face_head_head-square': .45, 'face_nose_nose-scale-horiz-incr': .2, 'face_chin_chin-prominent-incr': .15},
    'ka_human_hq_radiographer': {'face_head_head-round': .45, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_range_instructor': {'face_head_head-square': .55, 'face_chin_chin-prominent-incr': .3, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_office_manager': {'face_head_head-round': .5, 'face_nose_nose-scale-horiz-incr': .15, 'face_mouth_mouth-scale-horiz-incr': .15},
    'ka_human_hq_courier': {'face_head_head-oval': .4, 'face_nose_nose-scale-vert-incr': .2},
    'ka_human_hq_stage_manager': {'face_head_head-triangular': .35, 'face_chin_chin-width-decr': .3},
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
