"""More HQ people on the v3 pipeline (MakeHuman CC0 base, same KURO skeleton and 10 clips as ka_human_hq):
young woman (bob hair, sweater + jeans), office man (charcoal suit, shirt + tie, dress shoes), senior man (gray hair, cardigan + slacks).
run: python3 a_human_hq4.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_human_hq3 as H3
from kit import build
import copy

BASE = copy.deepcopy(H3.CFG)
VARIANTS = {
    'ka_human_hq_woman': dict(mix={'macrodetails_asian-female-young': .75, 'macrodetails_caucasian-female-young': .25,
                                   'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6,
                                   'macrodetails_universal-female-young-averagemuscle-minweight': .25},
                              height=1.63, hair='bob', gray=True, hair_col=0x6a4530, cap_col=0x4a3020, brows=40, brow_w=.0026, skin=1.03,
                              col={'HQ_Sweat': (.78, .55, .52), 'HQ_Chino': (.05, .09, .2), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.52, .48, .41),
                                   'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_suit': dict(height=1.77, outfit='suit', buttons=True, laces=False,
                             col={'HQ_Sweat': (.05, .055, .065), 'HQ_Chino': (.05, .055, .065), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                  'HQ_Shirt': (.92, .93, .95), 'HQ_Tie': (.015, .025, .09)}),
    'ka_human_hq_senior': dict(mix={'macrodetails_asian-male-young': .36, 'macrodetails_asian-male-old': .34, 'macrodetails_caucasian-male-young': .15,
                                    'macrodetails_caucasian-male-old': .15,
                                    'macrodetails_proportions_male-old-averagemuscle-averageweight-idealproportions': .4,
                                    'macrodetails_universal-male-old-averagemuscle-maxweight': .2},
                               height=1.70, hair_col=0x8a8a88, cap_col=0x7a7a78, brows=48, skin=.95, buttons=True, laces=False,
                               col={'HQ_Sweat': (.42, .34, .24), 'HQ_Chino': (.16, .16, .17), 'HQ_Sneaker': (.16, .08, .04), 'HQ_Sole': (.05, .04, .03),
                                    'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
}

VARIANTS2 = {
    'ka_human_hq_schoolgirl': dict(mix={'macrodetails_asian-female-young': .8, 'macrodetails_caucasian-female-young': .2, 'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .5, 'macrodetails_universal-female-young-averagemuscle-minweight': .35}, height=1.60, hair='bob', hair_col=0xd0a080, cap_col=0x4a3a30, brows=40, brow_w=.0026, skin=1.04,
                                   bottom='skirt', skirt=(1.03, .62, .024, .035, .004, (.03, .04, .11)), hem=.985, socks=(.42, (.92, .92, .92)), bow=0xc82a3a,
                                   laces=False, dress_shoes=True,
                                   col={'HQ_Sweat': (.92, .92, .93), 'HQ_Chino': (.03, .04, .11), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                        'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_schoolboy': dict(height=1.74, outfit='suit', buttons=True, laces=False,
                                  col={'HQ_Sweat': (.02, .03, .09), 'HQ_Chino': (.12, .12, .13), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                       'HQ_Shirt': (.92, .93, .95), 'HQ_Tie': (.35, .02, .04)}),
    'ka_human_hq_chef': dict(height=1.76, buttons=True, laces=False, dress_shoes=True, hat='chef', apron=(1.02, .52, .03, .02, 0, (.9, .9, .88)),
                             col={'HQ_Sweat': (.9, .9, .9), 'HQ_Chino': (.015, .015, .017), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                  'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_rider': dict(height=1.75, hat='helmet', laces=True,
                              col={'HQ_Sweat': (.02, .35, .28), 'HQ_Chino': (.015, .015, .02), 'HQ_Sneaker': (.1, .1, .1), 'HQ_Sole': (.8, .8, .78),
                                   'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
}
VARIANTS.update(VARIANTS2)

VARIANTS3 = {
    'ka_human_hq_doctor': dict(height=1.76, outfit='suit', buttons=True, laces=False, coat=.56,
                               col={'HQ_Sweat': (.93, .93, .92), 'HQ_Chino': (.14, .15, .17), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                    'HQ_Shirt': (.62, .74, .88), 'HQ_Tie': (.03, .05, .16)}),
    'ka_human_hq_nurse': dict(mix={'macrodetails_asian-female-young': .78, 'macrodetails_caucasian-female-young': .22, 'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6, 'macrodetails_universal-female-young-averagemuscle-minweight': .25}, height=1.62, hair='bob', hair_col=0xc89870, cap_col=0x3a2a22, brows=40, brow_w=.0026, skin=1.03, laces=True,
                              col={'HQ_Sweat': (.32, .55, .78), 'HQ_Chino': (.32, .55, .78), 'HQ_Sneaker': (.93, .93, .92), 'HQ_Sole': (.9, .9, .88),
                                   'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_police': dict(height=1.78, outfit='suit', buttons=True, laces=False, hat='police', dress_shoes=True,
                               col={'HQ_Sweat': (.025, .04, .09), 'HQ_Chino': (.025, .04, .09), 'HQ_Sneaker': (.008, .008, .008), 'HQ_Sole': (.02, .015, .012),
                                    'HQ_Shirt': (.6, .72, .86), 'HQ_Tie': (.02, .03, .08)}),
    'ka_human_hq_grandma': dict(mix={'macrodetails_asian-female-young': .15, 'macrodetails_asian-female-old': .65, 'macrodetails_caucasian-female-old': .2,
                                     'macrodetails_proportions_female-old-averagemuscle-averageweight-idealproportions': .4,
                                     'macrodetails_universal-female-old-averagemuscle-maxweight': .25},
                                height=1.55, hair='short', hair_col=0xb0aeaa, cap_col=0x9a9894, brows=36, brow_w=.0026, skin=.96, gray=True, buttons=True,
                                bottom='skirt', skirt=(1.03, .36, .026, .05, 0, (.18, .14, .2)), hem=.985, socks=(.3, (.6, .55, .5)), laces=False, dress_shoes=True,
                                col={'HQ_Sweat': (.55, .2, .25), 'HQ_Chino': (.18, .14, .2), 'HQ_Sneaker': (.05, .04, .035), 'HQ_Sole': (.03, .025, .02),
                                     'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_office_woman': dict(mix={'macrodetails_asian-female-young': .78, 'macrodetails_caucasian-female-young': .22, 'macrodetails_proportions_female-young-averagemuscle-averageweight-idealproportions': .6, 'macrodetails_universal-female-young-averagemuscle-minweight': .25}, height=1.65, hair='long', hair_col=0x8a6048, cap_col=0x2a1e18, brows=40, brow_w=.0026, skin=1.03,
                                     outfit='suit', tie=False, buttons=True, laces=False, dress_shoes=True,
                                     bottom='skirt', skirt=(1.03, .58, .02, .0, 0, (.04, .05, .09)), hem=.985,
                                     col={'HQ_Sweat': (.04, .05, .09), 'HQ_Chino': (.04, .05, .09), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                          'HQ_Shirt': (.94, .94, .95), 'HQ_Tie': (.25, .02, .04)}),
}
VARIANTS.update(VARIANTS3)

VARIANTS4 = {
    'ka_human_hq_worker': dict(height=1.74, hat='hardhat', laces=True,
                               col={'HQ_Sweat': (.9, .2, .0), 'HQ_Chino': (.06, .08, .1), 'HQ_Sneaker': (.18, .12, .06), 'HQ_Sole': (.05, .04, .03),
                                    'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_shirt_man': dict(height=1.76, buttons=True, laces=False, dress_shoes=True,
                                  col={'HQ_Sweat': (.82, .87, .93), 'HQ_Chino': (.08, .08, .09), 'HQ_Sneaker': (.012, .012, .012), 'HQ_Sole': (.02, .015, .012),
                                       'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_ajeossi': dict(mix={'macrodetails_asian-male-young': .4, 'macrodetails_asian-male-old': .35, 'macrodetails_caucasian-male-young': .1, 'macrodetails_caucasian-male-old': .15,
                                     'macrodetails_proportions_male-old-averagemuscle-averageweight-idealproportions': .3,
                                     'macrodetails_universal-male-old-averagemuscle-maxweight': .5, 'macrodetails_universal-male-young-averagemuscle-maxweight': .6},
                                height=1.69, hair_col=0x2a2624, cap_col=0x2a2624, brows=54, skin=.96, laces=True,
                                col={'HQ_Sweat': (.35, .4, .45), 'HQ_Chino': (.2, .18, .15), 'HQ_Sneaker': (.08, .07, .06), 'HQ_Sole': (.8, .78, .74),
                                     'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_tracksuit': dict(height=1.8, laces=True, zip=True,
                                  col={'HQ_Sweat': (.02, .03, .05), 'HQ_Chino': (.02, .03, .05), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.9, .9, .88),
                                       'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_hoodie': dict(height=1.77, laces=True, hood=True,
                               col={'HQ_Sweat': (.1, .105, .11), 'HQ_Chino': (.07, .12, .24), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.52, .48, .41),
                                    'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
}
VARIANTS.update(VARIANTS4)

def gray_textures():
    from PIL import Image
    import human_parts2 as P2, kit
    src = P2.hair_card_tex(); dst = os.path.join(kit.TEX, 'hq_hair_card_gray.png')
    im = Image.open(os.path.join(kit.TEX, os.path.basename(src)) if not os.path.isabs(src) else src).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]; v = (r + g + b) / 3
            px[x, y] = (int(70 + v * 1.6), int(70 + v * 1.6), int(68 + v * 1.6), a)
    im.save(dst)
    cs = Image.open(os.path.join(kit.TEX, 'hq_hair_streak.jpg')).convert('L').point(lambda v: 60 + int(v * 1.3))
    cs.convert('RGB').save(os.path.join(kit.TEX, 'hq_hair_streak_gray.jpg'), quality=92)
    return os.path.basename(dst)

def make(name):
    def fn(rt):
        H3.CFG.clear(); H3.CFG.update(copy.deepcopy(BASE)); H3.CFG.update(copy.deepcopy(VARIANTS[name]))
        if name == 'ka_human_hq_senior' or H3.CFG.get('gray'): H3.CFG['card_tex'] = gray_textures(); H3.CFG['cap_tex'] = 'hq_hair_streak_gray.jpg'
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
