"""HQ kids on the v3 pipeline (MakeHuman CC0 base incl. child macro targets, same KURO skeleton and 10 clips as ka_human_hq):
elementary boy (hoodie-less sweatshirt + chinos + sneakers), elementary girl (bob hair, knit + skirt + knee socks).
run: python3 a_human_hq5.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_human_hq3 as H3
from kit import build
import copy

BASE = copy.deepcopy(H3.CFG)
KB = {'macrodetails_asian-male-child': .8, 'macrodetails_caucasian-male-child': .2}
KG = {'macrodetails_asian-female-child': .5, 'macrodetails_asian-male-child': .35, 'macrodetails_caucasian-female-child': .15}
VARIANTS = {
    'ka_human_hq_kid_boy': dict(mix=KB, height=1.30, laces=True, brows=34, skin=1.04, hair_col=0x1e1a16, cap_col=0x16120f,
                                col={'HQ_Sweat': (.55, .3, .02), 'HQ_Chino': (.03, .05, .13), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.7, .14, .1),
                                     'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
    'ka_human_hq_kid_girl': dict(mix=KG, height=1.27, hair='bob', hair_col=0x6a4836, cap_col=0x2a1e18, brows=30, brow_w=.0024, skin=1.05,
                                 bottom='skirt', skirt=(.98, .6, .024, .04, .004, (.05, .06, .14)), hem=.94, socks=(.42, (.92, .92, .92)), bow=0xe04a6a,
                                 laces=True, col={'HQ_Sweat': (.62, .2, .28), 'HQ_Chino': (.04, .05, .1), 'HQ_Sneaker': (.92, .92, .9), 'HQ_Sole': (.9, .5, .6),
                                                  'HQ_Shirt': (.9, .9, .9), 'HQ_Tie': (.25, .02, .04)}),
}

def make(name):
    def fn(rt):
        H3.CFG.clear(); H3.CFG.update(copy.deepcopy(BASE)); H3.CFG.update(copy.deepcopy(VARIANTS[name]))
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
