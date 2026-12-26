"""HQ drama cast 8 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
nail artist (pink apron, long hair), painter woman (canvas apron over a denim shirt, bob), fishmonger (navy rubber
apron, cap), band guitarist (black zip jacket), skater girl (white zip jacket, navy skirt, long hair), streamer guy
(purple hoodie).  Made for the newer walk-in sets (nail salon, atelier, raw-fish restaurant, club room, ice rink,
streamer room).  run: python3 a_human_hq13.py [name ...]"""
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
    'ka_human_hq_nail_artist': dict(mix=FY, height=1.63, hair='long', hair_col=0x2a1810, cap_col=0x160e08, brows=38, brow_w=.0025, skin=1.05,
                                    laces=False, dress_shoes=True, apron=(1.02, .52, .03, .02, 0, (.7, .3, .4)),
                                    col=W({'HQ_Sweat': (.82, .8, .78), 'HQ_Chino': (.01, .01, .012), 'HQ_Sneaker': (.02, .02, .02), 'HQ_Sole': (.03, .025, .02)})),
    'ka_human_hq_painter_woman': dict(mix=FY, height=1.65, hair='bob', hair_col=0x3a2416, cap_col=0x20140c, brows=40, brow_w=.0026, skin=1.03,
                                      laces=True, apron=(1.05, .58, .03, .02, 0, (.55, .45, .32)),
                                      col=W({'HQ_Sweat': (.06, .12, .26), 'HQ_Chino': (.5, .44, .34), 'HQ_Sneaker': (.8, .8, .78), 'HQ_Sole': (.75, .74, .72)})),
    'ka_human_hq_fishmonger': dict(mix={'macrodetails_asian-male-young': .4, 'macrodetails_asian-male-old': .4, 'macrodetails_caucasian-male-old': .2,
                                        'macrodetails_universal-male-old-averagemuscle-maxweight': .4, 'macrodetails_universal-male-young-averagemuscle-maxweight': .4},
                                   height=1.7, hair_col=0x2a2624, cap_col=0x2a2624, brows=54, skin=.94, laces=True, hat='cap', hat_col=0x1a2a4a,
                                   apron=(1.08, .62, .035, .02, 0, (.02, .04, .12)),
                                   col=W({'HQ_Sweat': (.25, .27, .3), 'HQ_Chino': (.05, .05, .06), 'HQ_Sneaker': (.85, .85, .82), 'HQ_Sole': (.8, .8, .78)})),
    'ka_human_hq_band_guitarist': dict(mix=dict(MY, **{'macrodetails_universal-male-young-averagemuscle-minweight': .4}), height=1.79, zip=True, laces=True,
                                       hair_col=0x0a0806, cap_col=0x060404, brows=50, skin=1.0,
                                       col=W({'HQ_Sweat': (.006, .006, .007), 'HQ_Chino': (.01, .012, .02), 'HQ_Sneaker': (.85, .85, .84), 'HQ_Sole': (.02, .02, .02)})),
    'ka_human_hq_skater_girl': dict(mix=FY, height=1.6, hair='long', hair_col=0x1a120c, cap_col=0x100a06, brows=38, brow_w=.0025, skin=1.06,
                                    zip=True, laces=True, bottom='skirt', skirt=(1.03, .62, .024, .035, .004, (.03, .04, .12)), hem=.985, socks=(.42, (.92, .92, .92)),
                                    col=W({'HQ_Sweat': (.85, .86, .88), 'HQ_Chino': (.55, .45, .42), 'HQ_Sneaker': (.9, .9, .9), 'HQ_Sole': (.85, .85, .85)})),
    'ka_human_hq_streamer_guy': dict(mix=MY, height=1.76, laces=True, hood=True, hair_col=0x14100c, cap_col=0x0c0806, brows=50, skin=1.01,
                                     col=W({'HQ_Sweat': (.12, .04, .2), 'HQ_Chino': (.02, .02, .025), 'HQ_Sneaker': (.04, .04, .045), 'HQ_Sole': (.8, .8, .78)})),
}
FACE = {
    'ka_human_hq_nail_artist': {'face_head_head-oval': .6, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3, 'face_chin_chin-width-decr': .3},
    'ka_human_hq_painter_woman': {'face_head_head-round': .4, 'face_nose_nose-scale-horiz-decr': .2, 'face_eyebrows_eyebrows-trans-down': .2},
    'ka_human_hq_fishmonger': {'face_head_head-square': .6, 'face_cheek_r-cheek-bones-incr': .3, 'face_cheek_l-cheek-bones-incr': .3, 'face_nose_nose-scale-horiz-incr': .3},
    'ka_human_hq_band_guitarist': {'face_head_head-oval': .5, 'face_chin_chin-prominent-incr': .2, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_skater_girl': {'face_head_head-round': .5, 'face_eyes_r-eye-scale-incr': .35, 'face_eyes_l-eye-scale-incr': .35, 'face_chin_chin-width-decr': .4},
    'ka_human_hq_streamer_guy': {'face_head_head-round': .4, 'face_nose_nose-scale-horiz-decr': .2, 'face_eyes_r-eye-scale-incr': .15, 'face_eyes_l-eye-scale-incr': .15},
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
