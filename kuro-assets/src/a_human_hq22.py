"""HQ drama cast 17 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
baduk master (older man, grey hair, charcoal jacket), radio DJ (young woman, long hair, black top, dark jeans), archer
(young woman, bob, white top, navy trousers), stable hand (brown cap, olive top, brown trousers), museum docent (woman,
navy jacket, long navy skirt) and dock worker (orange cap, safety-orange top, navy trousers).  Made for the newer sets
(baduk club, radio booth, archery range, stable, museum hall, container port).  run: python3 a_human_hq22.py [name ...]"""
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
    'ka_human_hq_baduk_master': dict(mix=dict(mhbase.MIX, **{'macrodetails_asian-male-young': .2, 'macrodetails_asian-male-old': .7, 'macrodetails_caucasian-male-old': .1,
                                                             'macrodetails_universal-male-young-averagemuscle-minweight': .25}), height=1.68,
                                     outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                     hair_col=0x6a6664, cap_col=0x4a4644, brows=52, skin=.9, gray=True,
                                     col=W({'HQ_Sweat': (.03, .03, .035), 'HQ_Chino': (.05, .05, .055), 'HQ_Sneaker': (.02, .015, .01), 'HQ_Sole': (.015, .01, .008),
                                            'HQ_Shirt': (.7, .66, .58)})),
    'ka_human_hq_radio_dj': dict(mix=FY, height=1.65, hair='long', hair_col=0x140c08, cap_col=0x0c0604, brows=38, brow_w=.0024, skin=1.05, laces=True,
                                 col=W({'HQ_Sweat': (.01, .01, .012), 'HQ_Chino': (.02, .03, .07), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .85)})),
    'ka_human_hq_archer': dict(mix=dict(FY, **{'macrodetails_universal-female-young-averagemuscle-minweight': .15}), height=1.68, hair='bob',
                               hair_col=0x0c0806, cap_col=0x080402, brows=40, brow_w=.0025, skin=.98, laces=True,
                               col=W({'HQ_Sweat': (.85, .85, .84), 'HQ_Chino': (.006, .01, .035), 'HQ_Sneaker': (.03, .03, .03), 'HQ_Sole': (.85, .85, .85)})),
    'ka_human_hq_stable_hand': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .25}), height=1.75, laces=True, hat='cap', hat_col=0x5a3a1a,
                                    hair_col=0x0c0a08, cap_col=0x080604, brows=48, skin=.86,
                                    col=W({'HQ_Sweat': (.08, .1, .03), 'HQ_Chino': (.06, .035, .015), 'HQ_Sneaker': (.05, .03, .015), 'HQ_Sole': (.03, .02, .01)})),
    'ka_human_hq_museum_docent': dict(mix=FY, height=1.63, hair='bob', hair_col=0x2a1a10, cap_col=0x160e08, brows=40, brow_w=.0026, skin=1.04,
                                      outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                      bottom='skirt', skirt=(.98, .3, .025, .05, 0, (.01, .015, .04)), hem=.985,
                                      col=W({'HQ_Sweat': (.01, .015, .045), 'HQ_Chino': (.01, .015, .04), 'HQ_Sneaker': (.01, .01, .01), 'HQ_Sole': (.01, .01, .01),
                                             'HQ_Shirt': (.95, .94, .92)})),
    'ka_human_hq_dock_worker': dict(mix=dict(MY, **{'macrodetails_universal-male-young-maxmuscle-averageweight': .35, 'macrodetails_asian-male-old': .2}), height=1.77,
                                    laces=True, hat='cap', hat_col=0xe86a10,
                                    hair_col=0x0c0a08, cap_col=0x080604, brows=50, skin=.84,
                                    col=W({'HQ_Sweat': (.8, .28, .01), 'HQ_Chino': (.006, .01, .04), 'HQ_Sneaker': (.08, .05, .02), 'HQ_Sole': (.03, .02, .01)})),
}
FACE = {
    'ka_human_hq_baduk_master': {'face_head_head-oval': .5, 'face_nose_nose-scale-vert-incr': .2, 'face_chin_chin-prominent-incr': .1},
    'ka_human_hq_radio_dj': {'face_head_head-oval': .45, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_archer': {'face_head_head-oval': .35, 'face_cheek_r-cheek-bones-incr': .15, 'face_cheek_l-cheek-bones-incr': .15},
    'ka_human_hq_stable_hand': {'face_head_head-square': .4, 'face_nose_nose-scale-horiz-incr': .2},
    'ka_human_hq_museum_docent': {'face_head_head-round': .35, 'face_eyes_r-eye-scale-incr': .1, 'face_eyes_l-eye-scale-incr': .1},
    'ka_human_hq_dock_worker': {'face_head_head-square': .5, 'face_chin_chin-prominent-incr': .25},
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
