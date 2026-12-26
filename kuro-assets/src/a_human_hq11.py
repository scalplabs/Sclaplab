"""HQ drama cast 6 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
firefighter (navy duty zip jacket and cap), TV reporter woman (beige trench coat, long hair), tattoo artist (black
hoodie), idol trainee girl (pink zip jacket, long hair), music producer (long dark coat), market vendor (red apron,
short grey hair).  run: python3 a_human_hq11.py [name ...]"""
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
    'ka_human_hq_firefighter': dict(mix={'macrodetails_asian-male-young': .8, 'macrodetails_caucasian-male-young': .2, 'macrodetails_universal-male-young-maxmuscle-averageweight': .3},
                                    height=1.79, zip=True, hat='cap', hat_col=0x141c34, laces=True, hair_col=0x14100c, cap_col=0x0e0a08, brows=52, skin=.97,
                                    col=W({'HQ_Sweat': (.004, .007, .022), 'HQ_Chino': (.004, .006, .016), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.01, .01, .01)})),
    'ka_human_hq_reporter_woman': dict(mix=FY, height=1.66, hair='long', hair_col=0x1e140c, cap_col=0x120c08, brows=40, brow_w=.0026, skin=1.05,
                                       outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True, coat=.56,
                                       col=W({'HQ_Sweat': (.27, .19, .1), 'HQ_Chino': (.015, .015, .018), 'HQ_Sneaker': (.02, .015, .012), 'HQ_Sole': (.01, .01, .01),
                                              'HQ_Shirt': (.92, .92, .9)})),
    'ka_human_hq_tattoo_artist': dict(mix={'macrodetails_asian-male-young': .7, 'macrodetails_caucasian-male-young': .3},
                                      height=1.77, hood=True, laces=True, hair_col=0x0c0a08, cap_col=0x080604, brows=54, skin=.98,
                                      col=W({'HQ_Sweat': (.003, .003, .0035), 'HQ_Chino': (.004, .004, .005), 'HQ_Sneaker': (.85, .85, .84), 'HQ_Sole': (.8, .8, .78)})),
    'ka_human_hq_trainee_girl': dict(mix=FY, height=1.63, hair='long', hair_col=0x2a1a12, cap_col=0x1a100a, brows=38, brow_w=.0025, skin=1.07,
                                     zip=True, laces=True,
                                     col=W({'HQ_Sweat': (.32, .045, .1), 'HQ_Chino': (.004, .004, .005), 'HQ_Sneaker': (.88, .88, .87), 'HQ_Sole': (.82, .82, .8)})),
    'ka_human_hq_producer': dict(mix={'macrodetails_asian-male-young': .75, 'macrodetails_caucasian-male-young': .25},
                                 height=1.8, outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True, coat=.5, hair_col=0x16100c, cap_col=0x0e0a08, brows=50, skin=1.0,
                                 col=W({'HQ_Sweat': (.008, .01, .007), 'HQ_Chino': (.004, .004, .005), 'HQ_Sneaker': (.012, .01, .01), 'HQ_Sole': (.01, .01, .01),
                                        'HQ_Shirt': (.008, .008, .009)})),
    'ka_human_hq_market_vendor': dict(mix={'macrodetails_asian-female-young': .1, 'macrodetails_asian-female-old': .8, 'macrodetails_caucasian-female-old': .1},
                                      height=1.55, hair='short', gray=True, hair_col=0xb0aeaa, cap_col=0x9a9894, brows=34, brow_w=.0026, skin=.96, laces=True,
                                      apron=(1.08, .55, .03, .02, 0, (.28, .012, .008)),
                                      col=W({'HQ_Sweat': (.12, .035, .08), 'HQ_Chino': (.02, .02, .025), 'HQ_Sneaker': (.3, .3, .3), 'HQ_Sole': (.2, .2, .2)})),
}
FACE = {
    'ka_human_hq_firefighter': {'face_head_head-square': .5, 'face_chin_chin-prominent-incr': .3, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_reporter_woman': {'face_head_head-oval': .6, 'face_chin_chin-width-decr': .3, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_tattoo_artist': {'face_head_head-oval': .4, 'face_eyebrows_eyebrows-trans-down': .3, 'face_nose_nose-scale-vert-incr': .2},
    'ka_human_hq_trainee_girl': {'face_head_head-round': .4, 'face_chin_chin-width-decr': .4, 'face_eyes_r-eye-scale-incr': .35, 'face_eyes_l-eye-scale-incr': .35},
    'ka_human_hq_producer': {'face_head_head-oval': .5, 'face_nose_nose-scale-horiz-decr': .2, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3},
    'ka_human_hq_market_vendor': {'face_head_head-round': .6, 'face_head_head-fat-incr': .4, 'face_nose_nose-scale-horiz-incr': .3},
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
