"""HQ drama cast 5 on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton, 29 clips with expressions and actions):
heiress (cream jacket, camel skirt, long hair), teacher (brown knit, slacks), office intern (light-blue blouse, pleated
navy skirt, bob), building security guard (grey uniform, cap, tie), cleaner (blue cap, apron), hiker (red cap and
zip jacket).  run: python3 a_human_hq10.py [name ...]"""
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
    'ka_human_hq_heiress': dict(mix=FY, height=1.67, hair='long', hair_col=0x2a1a10, cap_col=0x160e08, brows=40, brow_w=.0026, skin=1.07,
                                outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                bottom='skirt', skirt=(1.03, .5, .02, .05, 0, (.62, .5, .36)), hem=.985,
                                col=W({'HQ_Sweat': (.86, .82, .74), 'HQ_Chino': (.62, .5, .36), 'HQ_Sneaker': (.55, .4, .25), 'HQ_Sole': (.3, .2, .12),
                                       'HQ_Shirt': (.95, .94, .92)})),
    'ka_human_hq_teacher_man': dict(mix={'macrodetails_asian-male-young': .5, 'macrodetails_asian-male-old': .3, 'macrodetails_caucasian-male-young': .2},
                                    height=1.74, buttons=True, laces=False, dress_shoes=True, hair_col=0x1a1410, cap_col=0x100c08, brows=48, skin=.99,
                                    col=W({'HQ_Sweat': (.07, .045, .025), 'HQ_Chino': (.09, .08, .06), 'HQ_Sneaker': (.06, .04, .03), 'HQ_Sole': (.03, .02, .015)})),
    'ka_human_hq_intern_woman': dict(mix=FY, height=1.61, hair='bob', hair_col=0x2a1e16, cap_col=0x1a1410, brows=40, brow_w=.0026, skin=1.05,
                                     buttons=True, laces=False, dress_shoes=True,
                                     bottom='skirt', skirt=(1.03, .56, .02, .03, 0, (.02, .025, .05)), hem=.985,
                                     col=W({'HQ_Sweat': (.3, .4, .62), 'HQ_Chino': (.02, .025, .05), 'HQ_Sneaker': (.01, .01, .01), 'HQ_Sole': (.01, .01, .01)})),
    'ka_human_hq_security_guard': dict(mix={'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .6, 'macrodetails_caucasian-male-old': .1},
                                       height=1.72, outfit='suit', tie=True, buttons=True, laces=False, hat='police', dress_shoes=True,
                                       hair_col=0x3a3632, cap_col=0x24201c, brows=46, skin=.96,
                                       col=W({'HQ_Sweat': (.035, .04, .045), 'HQ_Chino': (.03, .035, .04), 'HQ_Sneaker': (.01, .01, .01), 'HQ_Sole': (.01, .01, .01),
                                              'HQ_Shirt': (.55, .62, .72), 'HQ_Tie': (.02, .03, .07)})),
    'ka_human_hq_cleaner': dict(mix={'macrodetails_asian-female-young': .2, 'macrodetails_asian-female-old': .7, 'macrodetails_caucasian-female-old': .1},
                                height=1.56, hair='bob', hat='cap', hat_col=0x2a5a8a, hair_col=0x3a2e26, cap_col=0x241c16, brows=36, brow_w=.0026, skin=.97, laces=True,
                                apron=(1.08, .55, .03, .02, 0, (.2, .45, .7)),
                                col=W({'HQ_Sweat': (.5, .58, .66), 'HQ_Chino': (.12, .14, .18), 'HQ_Sneaker': (.85, .85, .85), 'HQ_Sole': (.8, .8, .78)})),
    'ka_human_hq_hiker': dict(mix={'macrodetails_asian-male-young': .2, 'macrodetails_asian-male-old': .7, 'macrodetails_caucasian-male-old': .1},
                              height=1.7, hat='cap', hat_col=0xa82a1a, zip=True, laces=True, hair_col=0x5a5650, cap_col=0x3a3632, brows=46, skin=.95,
                              col=W({'HQ_Sweat': (.22, .012, .006), 'HQ_Chino': (.03, .035, .03), 'HQ_Sneaker': (.2, .14, .08), 'HQ_Sole': (.08, .06, .04)})),
}
FACE = {
    'ka_human_hq_heiress': {'face_head_head-oval': .7, 'face_chin_chin-width-decr': .4, 'face_nose_nose-scale-horiz-decr': .3, 'face_eyes_r-eye-scale-incr': .2, 'face_eyes_l-eye-scale-incr': .2},
    'ka_human_hq_teacher_man': {'face_head_head-square': .3, 'face_nose_nose-scale-vert-incr': .3, 'face_cheek_r-cheek-bones-incr': .2, 'face_cheek_l-cheek-bones-incr': .2},
    'ka_human_hq_intern_woman': {'face_head_head-round': .5, 'face_eyes_r-eye-scale-incr': .3, 'face_eyes_l-eye-scale-incr': .3},
    'ka_human_hq_security_guard': {'face_head_head-square': .5, 'face_head_head-fat-incr': .3, 'face_eyebrows_eyebrows-trans-down': .3},
    'ka_human_hq_cleaner': {'face_head_head-round': .6, 'face_head_head-fat-incr': .3, 'face_nose_nose-scale-horiz-incr': .3},
    'ka_human_hq_hiker': {'face_head_head-square': .4, 'face_cheek_r-cheek-bones-incr': .4, 'face_cheek_l-cheek-bones-incr': .4, 'face_eyes_r-eye-scale-decr': .2, 'face_eyes_l-eye-scale-decr': .2},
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
