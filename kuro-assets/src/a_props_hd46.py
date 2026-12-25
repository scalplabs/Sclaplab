"""Props HD batch 46 (Korean city buildings as stand-alone HD set pieces, built with the detailed Yeouido kit instead of the early
box buildings): 15-storey apartment slab with balconies, AC units, piloti lobby, stair cores, rooftop machine rooms and big dong
number; 25-storey tall slab; apartment complex of three slabs with hedges and a ground plaza; glass office tower with lobby and
crown; stone office block; four-storey shop strip with lit blade signs and awnings; villa-style low building (one-room block).
All brands fictional (KURO).  run: python3 a_props_hd46.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import a_yd_kit as K

def _reset():
    K.reset_protos(); K.BLDG = None

def hd_apt_slab(rt):
    _reset()
    K.apartment(rt, 'apt', 0, 0, 0, 52.0, 15, rnd=random.Random('s1'), dong='101', brand='KURO PARK', front='apt_white')
    box('ground', (70, 34, .1), (0, 0, -.05), K.M('Plaza', 0x9a9890, 0, .85, tex='concrete_col.jpg'), rt)

def hd_apt_tall(rt):
    _reset()
    K.apartment(rt, 'apt', 0, 0, 0, 36.0, 25, rnd=random.Random('s2'), dong='203', brand='KURO PARK', front='apt_cream', D=13.5)
    box('ground', (54, 34, .1), (0, 0, -.05), K.M('Plaza', 0x9a9890, 0, .85, tex='concrete_col.jpg'), rt)

def hd_apt_complex(rt):
    _reset()
    for i, (x, y, fl, L) in enumerate(((-38, 0, 15, 46), (12, -6, 18, 46), (60, 6, 12, 40))):
        K.apartment(rt, f'apt{i}', x, y, 0, L, fl, rnd=random.Random(f'c{i}'), dong=str(101 + i), brand='KURO PARK', front=['apt_white', 'apt_cream', 'apt_white'][i])
    box('ground', (150, 60, .1), (10, 0, -.05), K.M('Plaza', 0x9a9890, 0, .85, tex='concrete_col.jpg'), rt)
    box('lawn', (150, 10, .12), (10, -22, -.04), K.M('Lawn', 0xffffff, 0, .9, tex='grass_col.jpg'), rt)

def hd_office_glass(rt):
    _reset()
    K.office(rt, 'office', K.chamfer(0, 0, 40, 28, 4), 30, 'cw_blue', random.Random('o1'), fh=4.0, crown='frame', sign='KURO')
    box('ground', (60, 46, .1), (0, 0, -.05), K.M('Plaza', 0x9a9890, 0, .85, tex='concrete_col.jpg'), rt)

def hd_office_stone(rt):
    _reset()
    K.office(rt, 'office', K.rect(0, 0, 34, 22), 14, 'stone_beige', random.Random('o2'), fh=3.8, lobby_h=6.0, sign='KURO')
    box('ground', (50, 38, .1), (0, 0, -.05), K.M('Plaza', 0x9a9890, 0, .85, tex='concrete_col.jpg'), rt)

def hd_shop_strip(rt):
    _reset()
    K.lowrise(rt, 'shops', K.rect(0, 0, 42, 14), 4, 'stone_grey', random.Random('l1'))
    box('pavement', (50, 22, .12), (0, 0, -.06), K.M('Pave', 0xb0aca4, 0, .85, tex='concrete_col.jpg'), rt)

def hd_villa_block(rt):
    _reset()
    K.lowrise(rt, 'villa', K.rect(0, 0, 18, 13), 5, 'stone_red', random.Random('v1'))
    box('pavement', (26, 20, .12), (0, 0, -.06), K.M('Pave', 0xb0aca4, 0, .85, tex='concrete_col.jpg'), rt)

ASSETS = {f'ka_{k}': globals()[k] for k in ('hd_apt_slab', 'hd_apt_tall', 'hd_apt_complex', 'hd_office_glass', 'hd_office_stone', 'hd_shop_strip', 'hd_villa_block')}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
