"""HQ drama cast 15 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
pawnbroker (older, dark green top, brown trousers), jockey (small, helmet, bright silks, white breeches), bank teller
(bob hair, navy top, grey trousers), mourner (long hair, all black, long skirt), apron ground crew (cap, high-vis yellow
top, navy trousers) and burglar (black cap, all black).  Made for the newer sets (pawn shop, race track, bank vault,
grave hill, jet tarmac).  run: python3 a_human_hq20.py [name ...]"""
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
    'ka_human_hq_pawnbroker': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .55, 'macrodetails_caucasian-male-old': .15,
                                                           'macrodetails_universal-male-young-averagemuscle-maxweight': .3}), height=1.68, laces=False,
                                   hair_col=0x3a3634, cap_col=0x2a2624, brows=52, skin=.9,
                                   col=W({'HQ_Sweat': (.02, .05, .025), 'HQ_Chino': (.12, .08, .05), 'HQ_Sneaker': (.05, .04, .03), 'HQ_Sole': (.04, .03, .02)})),
    'ka_human_hq_jockey': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .35}), height=1.6, laces=True, hat='helmet', hat_col=0xd82a2a,
                               hair_col=0x0c0a08, cap_col=0x080604, brows=46, skin=.9,
                               col=W({'HQ_Sweat': (.55, .01, .01), 'HQ_Chino': (.94, .94, .92), 'HQ_Sneaker': (.04, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_bank_teller': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .3}), height=1.63, hair='bob',
                                    hair_col=0x140a06, cap_col=0x0c0604, brows=36, brow_w=.0024, skin=1.05, laces=False,
                                    col=W({'HQ_Sweat': (.008, .012, .05), 'HQ_Chino': (.12, .12, .13), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_mourner': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .25}), height=1.62, hair='long', hem_hair=1.38,
                                hair_col=0x0c0806, cap_col=0x080604, brows=36, brow_w=.0024, skin=1.02, laces=False,
                                bottom='skirt', skirt=(.98, .3, .025, .05, 0, (.006, .006, .007)),
                                col=W({'HQ_Sweat': (.006, .006, .007), 'HQ_Chino': (.006, .006, .007), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02)})),
    'ka_human_hq_ground_crew': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-averageweight': .2}) if False else dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .2}),
                                    height=1.77, laces=True, hat='cap', hat_col=0x1a2a5a,
                                    hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.88,
                                    col=W({'HQ_Sweat': (.7, .8, .01), 'HQ_Chino': (.006, .01, .04), 'HQ_Sneaker': (.04, .04, .04), 'HQ_Sole': (.03, .03, .03)})),
    'ka_human_hq_burglar': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .25}), height=1.76, laces=True, hat='cap', hat_col=0x0a0a0c,
                                hair_col=0x0c0a08, cap_col=0x080604, brows=50, skin=.9,
                                col=W({'HQ_Sweat': (.005, .005, .006), 'HQ_Chino': (.006, .006, .007), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.02, .02, .02)})),
}
FACE = {
    'ka_human_hq_pawnbroker': {'face_head_head-round': .4, 'face_eyes_r-eye-scale-decr': .2, 'face_eyes_l-eye-scale-decr': .2, 'face_nose_nose-scale-horiz-incr': .25},
    'ka_human_hq_jockey': {'face_head_head-oval': .5, 'face_chin_chin-prominent-incr': .2},
    'ka_human_hq_bank_teller': {'face_head_head-oval': .5, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_mourner': {'face_head_head-oval': .55, 'face_chin_chin-width-decr': .3},
    'ka_human_hq_ground_crew': {'face_head_head-square': .45, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_burglar': {'face_head_head-oval': .4, 'face_nose_nose-scale-vert-incr': .2, 'face_chin_chin-prominent-incr': .2},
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
