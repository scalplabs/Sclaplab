"""Sets: a postpartum care-centre suite, and a TV home-shopping studio.
ka_set_postpartum_room: KURO 산후조리원 suite (6 x 4.5 m): a hospital-style adjustable bed with soft linens, a baby
  bassinet with a mobile, a breastfeeding chair, a sitz-bath stool, a mini fridge and kettle, a wardrobe, a sofa for
  the visitor, a big window with sheer curtains, a wall TV and a nurse-call button.  Clips: 'illuminate', 'mobile'
  (crib mobile turns), 'curtain' (sheer curtain drifts), 'bed' (bed back rises).
ka_set_homeshopping: KURO 홈쇼핑 studio (12 x 8 m): a bright set with a curved product counter, cookware and a skincare
  set on display, two host marks, a price board, an order-count screen ("주문 폭주"), studio cameras on pedestals,
  lighting grid and a floor monitor.  Clips: 'illuminate', 'orders' (order counter climbs, SOLD OUT stamp),
  'turntable' (product stand rotates), 'tally' (camera tally lights switch).
All names fictional (KURO).  run: python3 a_set_postpartum_homeshop.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def postpartum(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.25, 2.25, 2.7
    box('floor', (6, 4.5, .04), (0, 0, -.02), mat('PP_Floor', 0xffffff, 0, .5, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.3), rt); uv_box(rt.children[-1], 1.4)
    box('ceiling', (6, 4.5, .04), (0, 0, H + .02), mat('PP_Ceil', 0xfaf8f4, 0, .8), rt)
    wm = mat('PP_Wall', 0xf6efe6, 0, .85)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.6, 3.9, .5, 2.4)]), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('window', (.02, 3.3, 1.9), (X1, -.0, 1.45), mat('PP_Glass', 0xeef4f8, 0, .03, transm=.95, alpha=.2, double=True), rt)
    sheer = node('sheer', rt, (X1 - .15, 0, 0))
    for q in range(10): box(f'sheer{q}', (.02, .36, 2.2), (.015 * (q % 2), -1.6 + q * .36, 1.4), mat('PP_Sheer', 0xffffff, 0, .9, alpha=.45, double=True), sheer, rot=(0, 0, .25 * (1 if q % 2 else -1)))
    # adjustable bed against the back wall, head at +y
    bd = node('bed', rt, (-1.2, .9, 0))
    frame = mat('PP_BedFrame', 0xd8c8b0, 0, .4, tex='wood_oak_col.jpg')
    box('bd_frame', (1.2, 2.1, .4), (0, 0, .25), frame, bd)
    box('bd_head', (1.25, .08, 1.0), (0, 1.08, .6), frame, bd)
    rbox('bd_mat_foot', (1.1, 1.3, .18), (0, -.35, .54), mat('PP_Linen', 0xfaf8f4, 0, .9), bd, .05)
    back = node('bd_back', bd, (0, .3, .5))
    rbox('bd_mat_head', (1.1, .7, .18), (0, .35, .04), mat('PP_Linen', 0xfaf8f4, 0, .9), back, .05)
    rbox('bd_pillow', (.6, .3, .14), (0, .55, .2), mat('PP_Pillow', 0xffffff, 0, .9), back, .06)
    rbox('bd_duvet', (1.12, 1.2, .08), (0, -.4, .66), mat('PP_Duvet', 0xf4dce0, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), bd, .04)
    for sx in (-1, 1): box(f'bd_rail{sx}', (.03, .7, .25), (sx * .6, .1, .7), M_satin(), bd)
    # bassinet with mobile
    bs = node('bassinet', rt, (.4, 1.5, 0))
    for sx in (-1, 1): stick(f'bs_leg{sx}', (sx * .3, 0, 0), (sx * .25, 0, .7), .015, M_satin(), bs, 6)
    rbox('bs_basket', (.7, .4, .28), (0, 0, .85), mat('PP_Basket', 0xf4ece0, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=1.2), bs, .1)
    rbox('bs_mattress', (.62, .33, .04), (0, 0, .98), mat('PP_BabySheet', 0xe0ecf8, 0, .9), bs, .02)
    rbox('baby_wrap', (.25, .14, .1), (0, 0, 1.04), mat('PP_Swaddle', 0xf8e0e8, 0, .9), bs, .05)
    sphere('baby_head', .055, (.15, 0, 1.06), mat('PP_BabySkin', 0xf2d2c0, 0, .6), bs, 14, 8)
    stick('mb_arm', (-.35, 0, .9), (-.1, 0, 1.55), .01, M_satin(), bs, 6)
    mob = node('mobile', bs, (0, 0, 1.55))
    for q in range(5):
        a = q / 5 * 2 * PI
        stick(f'mb_str{q}', (.15 * math.cos(a), .15 * math.sin(a), 0), (.15 * math.cos(a), .15 * math.sin(a), -.18), .002, M_satin(), mob, 3)
        sphere(f'mb_toy{q}', .04, (.15 * math.cos(a), .15 * math.sin(a), -.2), mat(f'PP_Toy{q}', (0xf8c0c8, 0xc0d8f8, 0xf8e8a0, 0xc8f0c8, 0xe0c8f0)[q], 0, .6), mob, 10, 6)
    torus('mb_ring', .15, .006, (0, 0, 0), M_satin(), mob, 20, 4)
    # nursing chair, stool, fridge, wardrobe, sofa, TV
    nc = node('nursing_chair', rt, (1.6, 1.6, 0), (0, 0, -.6))
    cm = mat('PP_Chair', 0xe8dccc, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    rbox('nc_seat', (.6, .6, .15), (0, 0, .45), cm, nc, .06); rbox('nc_back', (.6, .15, .7), (0, .28, .85), cm, nc, .06, rot=(-.15, 0, 0))
    for sx in (-1, 1): rbox(f'nc_arm{sx}', (.12, .55, .2), (sx * .33, 0, .6), cm, nc, .05)
    for sx in (-1, 1):
        box(f'nc_rocker{sx}', (.04, .7, .04), (sx * .25, 0, .04), M_walnut(), nc)
        for sy in (-1, 1): stick(f'nc_leg{sx}{sy}', (sx * .25, sy * .22, .05), (sx * .25, sy * .2, .38), .02, M_walnut(), nc, 6)
    rbox('nc_pillow', (.5, .25, .12), (0, -.05, .58), mat('PP_NursePillow', 0xc0d8f0, 0, .9), nc, .06)
    rbox('fridge', (.5, .5, .85), (X0 + .35, -1.6, .43), mat('PP_Fridge', 0xf4f4f2, .1, .3), rt, .03)
    cyl('kettle', .08, .18, (X0 + .35, -1.6, .95), M_chrome(), rt, 14, r2=.06)
    box('wardrobe', (.6, 1.4, 2.1), (X0 + .32, .2, 1.05), mat('PP_Wardrobe', 0xd8c8b0, 0, .4, tex='wood_oak_col.jpg'), rt)
    sofa = node('sofa', rt, (1.0, -1.65, 0))
    sm = mat('PP_Sofa', 0xc8b8a8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    rbox('sf_seat', (1.6, .7, .4), (0, 0, .25), sm, sofa, .08); rbox('sf_back', (1.6, .2, .5), (0, -.28, .6), sm, sofa, .08)
    rbox('sitz', (.45, .4, .35), (-.3, -.9, .18), mat('PP_Sitz', 0xf0f0f4, 0, .3), rt, .05)
    rbox('tv', (1.1, .05, .65), (-.6, Y0 + .1, 1.6), M_blackgloss(), rt, .01)
    plane_uv('tv_scr', 1.04, .59, (-.6, Y0 + .13, 1.6), mat('PP_TVScr', 0xffffff, 0, .3, emit_tex=_tex('pp_tv.jpg', (520, 300), lambda im, d: ([d.line([(0, y), (520, y)], fill=(250, 230 - y // 6, 210)) for y in range(300)], d.text((260, 150), 'KURO 육아 채널', font=ImageFont.truetype(FK, 40), fill=(180, 90, 110), anchor='mm'))), emit_s=1.5, tex='pp_tv.jpg'), rt, rot=(0, 0, PI))
    rbox('nurse_call', (.08, .03, .12), (-1.9, Y1 - .08, 1.1), mat('PP_Call', 0xf4f4f4, 0, .3), rt, .01)
    sphere('nurse_btn', .02, (-1.9, Y1 - .1, 1.12), glow('PP_CallBtn', 0xff4a4a, 2), rt, 8, 6)
    sign('pp_name', ['KURO 산후조리원  ·  302호'], 1.6, .2, (.9, Y0 - .07, 2.2), (250, 246, 240), (150, 110, 100), rt, res=(800, 100), emit=0)
    plant('plant0', rt, (X1 - .4, -1.9, 0), .9)
    lights = node('lights', rt)
    for x in (-1.5, 1.0): cyl(f'cl{x}', .25, .03, (x, 0, H - .02), glow('PP_Lamp', 0xfff2e0, 8), lights, 20)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(mob, 'mobile', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    clip(sheer, 'curtain', 'location', [(t, (X1 - .15 - .06 * (1 + math.sin(t * 1.6)), .05 * math.sin(t * 1.1), 0)) for t in [i / 4 for i in range(17)]])
    clip(back, 'bed', 'rotation_euler', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (2.5, (.7, 0, 0)), (D_, (.7, 0, 0))])
    return rt

def orders_tex(n, sold=False):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 10, 40))
        d.text((W / 2, H_ * .2), '실시간 주문 수량', font=ImageFont.truetype(FK, int(H_ * .12)), fill=(255, 220, 80), anchor='mm')
        if not sold: d.text((W / 2, H_ * .55), f'{n:,}', font=ImageFont.truetype(FK, int(H_ * .34)), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, H_ * .86), '주문 폭주!  KURO 홈쇼핑', font=ImageFont.truetype(FK, int(H_ * .1)), fill=(255, 90, 140), anchor='mm')
        if sold:
            d.rounded_rectangle([W * .15, H_ * .3, W * .85, H_ * .75], radius=30, outline=(255, 40, 40), width=14)
            d.text((W / 2, H_ * .53), 'SOLD OUT', font=ImageFont.truetype(FK, int(H_ * .22)), fill=(255, 40, 40), anchor='mm')
    return fn

def price_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(255, 255, 255)); d.rectangle([0, 0, W, H_ * .28], fill=(230, 30, 70))
    d.text((W / 2, H_ * .14), '오늘 단 하루 방송 특가', font=ImageFont.truetype(FK, int(H_ * .12)), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, H_ * .48), '프리미엄 냄비 5종 세트', font=ImageFont.truetype(FK, int(H_ * .11)), fill=(30, 30, 40), anchor='mm')
    d.text((W * .3, H_ * .74), '159,000', font=ImageFont.truetype(FK, int(H_ * .1)), fill=(150, 150, 150), anchor='mm')
    d.line([(W * .15, H_ * .74), (W * .45, H_ * .74)], fill=(150, 150, 150), width=4)
    d.text((W * .7, H_ * .74), '79,900원', font=ImageFont.truetype(FK, int(H_ * .16)), fill=(230, 30, 70), anchor='mm')
    d.text((W / 2, H_ * .92), '무이자 6개월 · 무료배송', font=ImageFont.truetype(FK, int(H_ * .07)), fill=(60, 60, 70), anchor='mm')

def homeshopping(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 5
    box('floor', (12, 8, .04), (0, 0, -.02), mat('HS_Floor', 0x2a2a30, 0, .5), rt)
    box('ceiling', (12, 8, .04), (0, 0, H + .02), mat('HS_Ceil', 0x14141a, 0, .8), rt)
    wm = mat('HS_Wall', 0x1e1e24, 0, .8)
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        wall(nm, a, b, rt, [], z1=H, m=wm, t=.2)
    # bright set area at the back half
    box('set_floor', (8, 4, .06), (0, 1.8, .03), mat('HS_SetFloor', 0xf4f0ea, 0, .2, coat=.8), rt)
    cyc = mat('HS_Cyc', 0xfaf6f0, 0, .8)
    box('set_back', (8, .1, 3.4), (0, 3.8, 1.7), cyc, rt)
    for sx in (-1, 1): box(f'set_wing{sx}', (.1, 2.0, 3.4), (sx * 4, 2.8, 1.7), cyc, rt)
    stick('set_led', (-4, 3.74, 3.3), (4, 3.74, 3.3), .03, glow('HS_LED', 0xff6aa0, 6), rt, 6)
    sign('hs_logo', ['KURO 홈쇼핑'], 3.0, .6, (0, 3.74, 2.9), (250, 246, 240), (230, 30, 70), rt, res=(900, 180), emit=1)
    # curved counter
    ct = node('counter', rt, (0, 1.6, 0))
    for q in range(9):
        a = -.6 + q * .15; x = 3.5 * math.sin(a); y = -3.5 * math.cos(a) + 3.5
        box(f'ct_seg{q}', (.6, .7, .95), (x, y, .48), mat('HS_Counter', 0xffffff, 0, .25, coat=.8), ct, rot=(0, 0, a))
        box(f'ct_top{q}', (.62, .74, .04), (x, y, .97), mat('HS_CounterTop', 0xe8d8c8, .1, .2, coat=.8), ct, rot=(0, 0, a))
    stick('ct_glow', (-2.0, -.1, .1), (2.0, -.1, .1), .02, glow('HS_CtLED', 0xff6aa0, 5), ct, 6)
    # cookware display + turntable
    steel = mat('HS_Steel', 0xd8dce0, .9, .2)
    for q, (x, r, h) in enumerate(((-1.4, .14, .14), (-.95, .12, .2), (.95, .1, .1), (1.4, .16, .1))):
        cyl(f'pot{q}', r, h, (x, 1.55, .99 + h / 2), steel, rt, 24)
        cyl(f'pot{q}_lid', r + .005, .015, (x, 1.55, .99 + h + .01), mat('HS_Glass', 0xeef4f8, 0, .03, transm=.9, alpha=.4), rt, 24)
        sphere(f'pot{q}_knob', .02, (x, 1.55, .99 + h + .03), M_blackgloss(), rt, 10, 6)
    tt = node('turntable', rt, (0, 1.55, .99))
    cyl('tt_disc', .32, .05, (0, 0, .025), mat('HS_Turn', 0x2a2a30, .3, .3, coat=.8), tt, 32)
    cyl('tt_pot', .18, .2, (0, 0, .15), steel, tt, 28)
    for sx in (-1, 1): box(f'tt_handle{sx}', (.08, .03, .02), (sx * .22, 0, .22), M_blackgloss(), tt)
    for q in range(4): rbox(f'skin{q}', (.06, .06, .14), (-2.2 + q * .1, 1.9, 1.06), mat(f'HS_Skin{q}', (0xf8e0e8, 0xffffff, 0xe0ecf8, 0xf0d8c0)[q], 0, .2, coat=.8), rt, .02)
    # host marks
    for sx in (-1, 1): cyl(f'mark{sx}', .2, .005, (sx * .9, .55, .065), mat('HS_Mark', 0xf0c040, 0, .5), rt, 3)
    # price board + order screen
    plane_uv('price_board', 1.4, .9, (-2.9, 2.6, 1.6), mat('HS_Price', 0xffffff, 0, .3, emit_tex=_tex('hs_price.jpg', (800, 520), price_tex), emit_s=1.2, tex='hs_price.jpg'), rt, rot=(0, 0, -.5))
    os_ = node('order_screen', rt, (2.9, 2.6, 1.7), (0, 0, .5))
    box('os_frame', (1.6, .08, .95), (0, .05, 0), M_blackgloss(), os_)
    ords = []
    for q, (n, sold) in enumerate(((1284, False), (5372, False), (9999, True))):
        g = node(f'os_state{q}', os_)
        plane_uv(f'os_scr{q}', 1.5, .85, (0, -.001 * q, 0), mat(f'HS_Orders{q}', 0xffffff, 0, .3, emit_tex=_tex(f'hs_orders{q}.jpg', (800, 450), orders_tex(n, sold)), emit_s=2, tex=f'hs_orders{q}.jpg'), g)
        if q: g.scale = OFF
        ords.append(g)
    # studio cameras on pedestals
    tallies = []
    for q, (x, y, rz) in enumerate(((-3.0, -2.6, -.45), (0, -3.0, 0), (3.0, -2.6, .45))):
        cmn = node(f'camera{q}', rt, (x, y, 0), (0, 0, rz))
        cyl(f'cam{q}_base', .45, .12, (0, 0, .1), M_blackmatte(), cmn, 20)
        stick(f'cam{q}_column', (0, 0, .15), (0, 0, 1.3), .07, M_satin(), cmn, 10)
        rbox(f'cam{q}_body', (.3, .6, .32), (0, .05, 1.5), mat('HS_Cam', 0x2a2a2e, .3, .4), cmn, .04)
        cyl(f'cam{q}_lens', .1, .35, (0, .5, 1.5), M_blackgloss(), cmn, 16, rot=(PI / 2, 0, 0))
        rbox(f'cam{q}_vf', (.25, .2, .18), (0, -.3, 1.6), M_blackmatte(), cmn, .02)
        tl = node(f'cam{q}_tally', cmn, (0, .1, 1.7)); sphere(f'cam{q}_tl', .025, (0, 0, 0), glow('HS_Tally', 0xff2020, 10), tl, 8, 6)
        tl.scale = OFF if q else (1, 1, 1); tallies.append(tl)
    rbox('floor_monitor', (.6, .3, .4), (0, -.4, .2), M_blackmatte(), rt, .03, rot=(.4, 0, 0))
    # lighting grid
    for q in range(4): stick(f'grid_x{q}', (-5, -2 + q * 1.8, 4.6), (5, -2 + q * 1.8, 4.6), .04, M_satin(), rt, 6)
    lights = node('lights', rt)
    for q in range(8):
        x = -4.2 + q * 1.2
        cyl(f'spot{q}', .15, .3, (x, -.2 + (q % 2) * 1.8, 4.35), M_blackmatte(), rt, 14)
        cyl(f'spot{q}_lens', .13, .01, (x, -.2 + (q % 2) * 1.8, 4.19), glow('HS_Spot', 0xfff8f0, 20), lights, 14)
    for x in (-2.5, 0, 2.5): box(f'softbox{x}', (1.4, .9, .05), (x, -.6, 3.6), glow('HS_Soft', 0xfff6ee, 8), lights, rot=(.6, 0, 0))
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(ords[0], 'orders', 'scale', [(0, (1, 1, 1)), (1.2, (1, 1, 1)), (1.25, OFF), (D_, OFF2)])
    clip(ords[1], 'orders', 'scale', [(0, OFF), (1.2, OFF), (1.25, (1, 1, 1)), (2.6, (1, 1, 1)), (2.65, OFF), (D_, OFF2)])
    clip(ords[2], 'orders', 'scale', [(0, OFF), (2.6, OFF), (2.65, (1.15, 1.15, 1.15)), (2.8, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(tt, 'turntable', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    for q, tl in enumerate(tallies):
        on = lambda t: int(t / 1.33) % 3 == q
        clip(tl, 'tally', 'scale', [(0, (1, 1, 1) if q == 0 else OFF)] + [(t, (1, 1, 1) if on(t) else OFF) for t in [i / 8 for i in range(1, 33)]])
    return rt

for f in (postpartum, homeshopping): f.keep_origin = True
ASSETS = {'ka_set_postpartum_room': postpartum, 'ka_set_homeshopping': homeshopping}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
