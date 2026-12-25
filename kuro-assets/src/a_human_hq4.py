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
                              height=1.63, hair='bob', hair_col=0xe0b898, cap_col=0x5a4636, brows=40, brow_w=.0026, skin=1.03,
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
        if name == 'ka_human_hq_senior': H3.CFG['card_tex'] = gray_textures(); H3.CFG['cap_tex'] = 'hq_hair_streak_gray.jpg'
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
