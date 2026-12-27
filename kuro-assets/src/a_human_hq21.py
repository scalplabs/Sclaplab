"""HQ drama cast 16 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
potter (bob hair, clay-brown top, grey trousers), tea farmer (older woman, pink cap, green top, dark trousers),
postal worker (navy cap, sky-blue top, navy trousers), tailor (older man, charcoal top, grey trousers), rafting guide
(white helmet, orange top, black trousers) and lifeguard (red cap, red top, yellow trousers).  Made for the newer sets
(pottery studio, tea field, post office, tailor shop, rafting gorge, water park).  run: python3 a_human_hq21.py [name ...]"""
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
    'ka_human_hq_potter': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .2}), height=1.64, hair='bob',
                               hair_col=0x1a0e08, cap_col=0x100604, brows=36, brow_w=.0024, skin=1.04, laces=True,
                               col=W({'HQ_Sweat': (.2, .1, .05), 'HQ_Chino': (.12, .12, .13), 'HQ_Sneaker': (.7, .68, .64), 'HQ_Sole': (.6, .58, .55)})),
    'ka_human_hq_tea_farmer': dict(mix=dict(FY, **{'macrodetails_asian-female-young': .3, 'macrodetails_asian-female-old': .6, 'macrodetails_caucasian-female-young': .1,
                                                   'macrodetails_universal-female-young-averagemuscle-minweight': .0}), height=1.56, hair='bob', hat='cap', hat_col=0xe86a9a,
                                   hair_col=0x2a2624, cap_col=0x1a1816, brows=40, brow_w=.0024, skin=.92, laces=True,
                                   col=W({'HQ_Sweat': (.03, .12, .04), 'HQ_Chino': (.02, .02, .03), 'HQ_Sneaker': (.4, .36, .3), 'HQ_Sole': (.3, .28, .25)})),
    'ka_human_hq_postal_worker': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .2}), height=1.74, laces=True, hat='cap', hat_col=0x0a1a4a,
                                      hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.9,
                                      col=W({'HQ_Sweat': (.15, .35, .7), 'HQ_Chino': (.006, .01, .04), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_tailor': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .55, 'macrodetails_caucasian-male-old': .15,
                                                       'macrodetails_universal-male-young-averagemuscle-minweight': .2}), height=1.7, laces=False,
                               hair_col=0x5a5654, cap_col=0x3a3634, brows=50, skin=.92, gray=True,
                               col=W({'HQ_Sweat': (.02, .02, .025), 'HQ_Chino': (.1, .1, .11), 'HQ_Sneaker': (.03, .02, .015), 'HQ_Sole': (.02, .015, .01)})),
    'ka_human_hq_rafting_guide': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .35}), height=1.79, laces=True, hat='helmet', hat_col=0xd82a2a,
                                      hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.86,
                                      col=W({'HQ_Sweat': (.75, .2, .01), 'HQ_Chino': (.006, .006, .007), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_lifeguard': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .3}), height=1.8, laces=True, hat='cap', hat_col=0xd82a2a,
                                  hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=.84,
                                  col=W({'HQ_Sweat': (.6, .02, .02), 'HQ_Chino': (.75, .6, .02), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .85)})),
}
FACE = {
    'ka_human_hq_potter': {'face_head_head-oval': .5, 'face_eyes_r-eye-scale-incr': .15, 'face_eyes_l-eye-scale-incr': .15},
    'ka_human_hq_tea_farmer': {'face_head_head-round': .45, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_postal_worker': {'face_head_head-oval': .4, 'face_nose_nose-scale-horiz-incr': .15},
    'ka_human_hq_tailor': {'face_head_head-oval': .45, 'face_nose_nose-scale-vert-incr': .25, 'face_chin_chin-prominent-incr': .15},
    'ka_human_hq_rafting_guide': {'face_head_head-square': .45, 'face_chin_chin-prominent-incr': .25},
    'ka_human_hq_lifeguard': {'face_head_head-square': .35, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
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
