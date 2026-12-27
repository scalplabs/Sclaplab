"""Sets: a neighbourhood post office, and a bespoke tailor's shop.
ka_set_post_office: KURO우체국 (12 x 9 m): a long service counter with glass screens and four windows, a queue ticket
  machine with a number display, a parcel scale and box shelf, a wall of PO boxes, a stamp vending machine, a
  writing desk with forms, an ATM, a red post box outside the door and a rack of parcels on a trolley.  Clips:
  'illuminate', 'queue' (the called number changes and chimes), 'scale' (the parcel scale settles), 'door' (the
  automatic doors slide), 'trolley' (the parcel trolley rolls).
ka_set_tailor_shop: KURO 테일러 (8 x 6 m): a fitting area with a three-way mirror and a round platform, dress forms
  in half-made jackets, bolts of cloth on wall racks, a cutting table with shears, chalk and pattern paper, a
  sewing machine, a rail of suits, a leather armchair and warm pendant lamps.  Clips: 'illuminate', 'needle' (the
  machine needle runs), 'platform' (the fitting platform turns), 'lamps' (the pendants sway).
All names fictional.  run: python3 a_set_postoffice_tailor.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign as _sign, glow, tile_tex, FK
from PIL import ImageFont

PI = math.pi
OFF = (.001, .001, .001)

def sign(name, lines, w, h, loc, bg, fg, *a, **k):
    c = lambda v: ((v >> 16) & 255, (v >> 8) & 255, v & 255) if isinstance(v, int) else v
    return _sign(name, lines, w, h, loc, c(bg), c(fg), *a, **k)

def pobox_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(120, 110, 90))
    f = ImageFont.truetype(FK, 16); n = 0
    for r in range(6):
        for c in range(12):
            x0 = c * W / 12; y0 = r * H_ / 6
            d.rectangle([x0 + 3, y0 + 3, x0 + W / 12 - 3, y0 + H_ / 6 - 3], fill=(196, 170, 110), outline=(140, 120, 80), width=2)
            d.rectangle([x0 + 10, y0 + 22, x0 + W / 12 - 10, y0 + 30], fill=(90, 80, 60))
            n += 1; d.text((x0 + 8, y0 + 5), f'{n:03d}', fill=(60, 50, 30), font=f)
            d.ellipse([x0 + W / 12 - 20, y0 + H_ / 6 - 22, x0 + W / 12 - 10, y0 + H_ / 6 - 12], fill=(80, 70, 50))

def qnum_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(10, 10, 14))
        f = ImageFont.truetype(FK, 40); fb = ImageFont.truetype(FK, 110)
        d.text((W * .3, 50), '번호', fill=(220, 220, 220), font=f, anchor='mm'); d.text((W * .75, 50), '창구', fill=(220, 220, 220), font=f, anchor='mm')
        d.text((W * .3, 160), ('0127', '0128')[v], fill=(255, 60, 40), font=fb, anchor='mm'); d.text((W * .75, 160), ('2', '3')[v], fill=(255, 200, 60), font=fb, anchor='mm')
    return fn

def post_office(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4.5, 4.5, 3.2
    rr = random.Random(2341)
    uv_box(box('floor', (12, 9, .04), (0, 0, -.02), mat('PSO_Floor', 0xffffff, 0, .3, tex=_tex('pso_floor.jpg', (512, 512), tile_tex((214, 214, 210), (180, 180, 176), 6)), coat=.6), rt), 1.0)
    box('ceiling', (12, 9, .04), (0, 0, H + .02), mat('PSO_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('PSO_Wall', 0xf0ece4, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(1.0, 3.2, 0, 2.5), (4.2, 11.0, .8, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('front_glass', (6.8, .02, 1.8), (1.6, Y0, 1.7), mat('PSO_Glass', 0xd8e4e8, 0, .05, alpha=.15), rt)
    box('fascia', (12, .05, .5), (0, Y1 - .1, 2.9), mat('PSO_Red', 0xd02a2a, 0, .45), rt)
    sign('fascia_txt', ['KURO우체국  우편 · 택배 · 예금'], 7, .4, (-1, Y1 - .14, 2.9), (208, 42, 42), (255, 255, 255), rt, fs=70, emit=.3, res=(1100, 70))
    sign('front_txt', ['KURO우체국'], 2.6, .5, (1.6, Y0 - .02, 2.85), (208, 42, 42), (255, 255, 255), rt, fs=90, emit=.5, res=(600, 120))
    # automatic sliding doors
    doors = []
    for sx in (-1, 1):
        dr = node(f'door{sx}', rt, (-3.9 + sx * .55, Y0, 0))
        box(f'dr{sx}_g', (1.08, .03, 2.4), (0, 0, 1.2), mat('PSO_Glass', 0xd8e4e8, 0, .05, alpha=.25), dr)
        box(f'dr{sx}_f', (1.1, .05, .06), (0, 0, 2.4), M_satin(), dr)
        doors.append((dr, sx))
    # counter
    ct = node('counter', rt, (1.0, 1.6, 0))
    box('ct_b', (8, .8, 1.05), (0, 0, .52), mat('PSO_Wood', 0xb89a70, 0, .5), ct)
    box('ct_top', (8.1, .9, .05), (0, 0, 1.07), mat('PSO_Top', 0xe8e4dc, 0, .3), ct)
    for k in range(4):
        x = -3 + k * 2
        box(f'ct_screen{k}', (1.8, .02, .75), (x, .1, 1.5), mat('PSO_Glass2', 0xd8e4e8, 0, .03, alpha=.12), ct)
        box(f'ct_slot{k}', (.35, .03, .08), (x, .1, 1.12), M_satin(), ct)
        sign(f'ct_num{k}', [f'{k + 1}번 창구'], .6, .18, (x, .09, 1.95), (208, 42, 42), (255, 255, 255), ct, fs=60, emit=.6, res=(300, 90))
        box(f'ct_pc{k}', (.45, .03, .3), (x - .4, .3, 1.32), M_blackgloss(), ct)
        if k: box(f'ct_div{k}', (.04, .7, .8), (x - 1, .1, 1.5), mat('PSO_Wood', 0xb89a70, 0, .5), ct)
    sc = node('scale', ct, (3.6, -.1, 1.1))
    box('sc_base', (.5, .4, .08), (0, 0, 0), M_satin(), sc)
    plat = node('sc_plat', sc, (0, 0, .06))
    box('sc_top', (.48, .38, .02), (0, 0, 0), M_chrome(), plat)
    rbox('sc_parcel', (.35, .28, .22), (0, 0, .12), mat('PSO_Box', 0xc8a070, 0, .8), plat, .01)
    box('sc_lcd', (.12, .01, .05), (0, -.21, .02), glow('PSO_LCD', 0x80ff90, 3), sc)
    # queue machine + display
    qm = node('queue', rt, (-1.4, -1.0, 0))
    rbox('qm_b', (.35, .3, 1.2), (0, 0, .6), mat('PSO_Red', 0xd02a2a, 0, .45), qm, .04)
    box('qm_btn', (.2, .02, .08), (0, -.16, 1.0), glow('PSO_Btn', 0xffe080, 3), qm)
    box('qm_ticket', (.06, .02, .08), (0, -.16, .88), mat('PSO_Ticket', 0xf4f4f0, 0, .6), qm)
    qd = node('qdisp', rt, (-4.0, Y1 - .14, 2.25))
    qv = []
    for v in range(2):
        vn = node(f'qv{v}', qd)
        plane_uv(f'qd{v}', 1.4, .7, (0, -.004 * v, 0), mat(f'PSO_Q{v}', 0xffffff, 0, .4, tex=_tex(f'pso_q{v}.jpg', (500, 250), qnum_fn(v)), emit=0xffffff, emit_tex=True, emit_s=1.2), vn)
        qv.append(vn)
    qv[1].scale = OFF
    # PO box wall on west wall
    plane_uv('poboxes', 4.8, 2.0, (X0 + .09, -1.2, 1.3), mat('PSO_POBox', 0xffffff, .6, .35, tex=_tex('pso_pobox.jpg', (960, 480), pobox_fn)), rt, rot=(0, 0, PI / 2))
    sv = node('stampvend', rt, (X0 + .35, 2.6, 0), (0, 0, PI / 2))
    rbox('sv_b', (.8, .6, 1.7), (0, 0, .85), mat('PSO_Vend', 0x2a5a9a, .3, .4), sv, .04)
    box('sv_s', (.5, .01, .35), (0, -.31, 1.3), glow('PSO_VendS', 0xe8f0ff, 2), sv)
    wd = node('writedesk', rt, (-2.2, -2.8, 0))
    box('wd_top', (2.4, .7, .05), (0, 0, 1.05), mat('PSO_Wood', 0xb89a70, 0, .5), wd)
    box('wd_b', (2.3, .6, 1.0), (0, 0, .5), mat('PSO_Wood', 0xb89a70, 0, .5), wd)
    for k in range(6): box(f'form{k}', (.21, .3, .002), (-.9 + k * .36, .1, 1.077), mat('PSO_Form', 0xf4f0e8, 0, .7), wd, rot=(0, 0, rr.uniform(-.2, .2)))
    for k in range(3): stick(f'pen{k}', (-.6 + k * .6, -.15, 1.08), (-.45 + k * .6, -.2, 1.08), .006, M_blackmatte(), wd, 4)
    atm = node('atm', rt, (X1 - .4, -2.6, 0), (0, 0, -PI / 2))
    rbox('atm_b', (.8, .6, 1.8), (0, 0, .9), mat('PSO_ATM', 0xd8d8d4, .4, .3), atm, .04)
    box('atm_s', (.45, .01, .32), (0, -.31, 1.35), glow('PSO_ATMS', 0x80b0ff, 2.5), atm)
    sign('atm_l', ['KURO 예금 ATM'], .7, .15, (0, -.31, 1.7), (216, 216, 212), (208, 42, 42), atm, fs=60, emit=.2, res=(400, 90))
    # parcel shelves behind the counter
    for k in range(3):
        x = -2 + k * 2.6
        for z in (.4, 1.0, 1.6, 2.2):
            box(f'ps{k}_{z}', (2.2, .5, .03), (x, Y1 - .4, z), M_satin(), rt)
            for j in range(4):
                s_ = rr.uniform(.25, .45); rbox(f'pp{k}{z}{j}', (s_, .35, s_ * .7), (x - .8 + j * .52, Y1 - .4, z + .015 + s_ * .35), mat('PSO_Box', 0xc8a070, 0, .8), rt, .01)
    tr = node('trolley', rt, (4.8, 3.2, 0))
    box('tr_deck', (1.0, .6, .05), (0, 0, .25), M_satin(), tr)
    stick('tr_h', (.5, -.3, .25), (.5, -.3, 1.0), .02, M_satin(), tr, 6)
    stick('tr_h2', (.5, .3, .25), (.5, .3, 1.0), .02, M_satin(), tr, 6)
    for sx in (-1, 1):
        for sy in (-1, 1): torus(f'tr_w{sx}{sy}', .08, .03, (sx * .42, sy * .25, .1), M_blackmatte(), tr, 10, 4, rot=(PI / 2, 0, 0))
    for j in range(5): rbox(f'tr_p{j}', (.4, .35, .25), (-.25 + (j % 2) * .45, 0, .4 + (j // 2) * .26), mat('PSO_Box', 0xc8a070, 0, .8), tr, .01)
    pb = node('postbox', rt, (-.8, Y0 - 1.2, 0))
    rbox('pb_b', (.5, .45, 1.1), (0, 0, .55), mat('PSO_Red', 0xd02a2a, 0, .4, coat=.6), pb, .1)
    box('pb_slot', (.3, .02, .04), (0, -.23, .9), M_blackmatte(), pb)
    box('street', (30, 8, .04), (0, -9, -.03), mat('PSO_Asph', 0x2a2c30, 0, .7), rt)
    lights = node('lights', rt)
    for k in range(6): box(f'pl{k}', (1.4, .25, .03), (-4 + (k % 3) * 4, -1.5 + (k // 3) * 3, H - .03), glow('PSO_PL', 0xf4f8ff, 12), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(qv[0], 'queue', 'scale', [(0, (1, 1, 1)), (1.5, (1, 1, 1)), (1.52, OFF), (D_, OFF)], linear=True)
    clip(qv[1], 'queue', 'scale', [(0, OFF), (1.5, OFF), (1.52, (1, 1, 1)), (D_, (1, 1, 1))], linear=True)
    clip(plat, 'scale', 'location', [(t / 10, (0, 0, .06 - .015 * math.exp(-t / 10 * 2) * math.cos(t / 10 * 14))) for t in range(61)])
    for dr, sx in doors: clip(dr, 'door', 'location', [(0, (-3.9 + sx * .55, Y0, 0)), (.4, (-3.9 + sx * .55, Y0, 0)), (1.0, (-3.9 + sx * 1.55, Y0, 0)), (3.0, (-3.9 + sx * 1.55, Y0, 0)), (3.6, (-3.9 + sx * .55, Y0, 0)), (D_, (-3.9 + sx * .55, Y0, 0))])
    clip(tr, 'trolley', 'location', [(0, (4.8, 3.2, 0)), (.5, (4.8, 3.2, 0)), (3.5, (1.0, 3.2, 0)), (D_, (1.0, 3.2, 0))])
    return rt

def cloth_fn(im, d):
    W, H_ = im.size; rr = random.Random(2342); d.rectangle([0, 0, W, H_], fill=(70, 60, 50))
    cols = [(40, 46, 70), (70, 70, 74), (110, 86, 60), (30, 30, 34), (90, 40, 40), (160, 150, 130), (60, 80, 70), (120, 120, 130)]
    for k in range(12):
        x0 = k * W / 12; c = cols[k % len(cols)]
        d.rectangle([x0 + 2, 0, x0 + W / 12 - 2, H_], fill=c)
        if k % 3 == 0:
            for y in range(0, H_, 8): d.line([(x0 + 2, y), (x0 + W / 12 - 2, y)], fill=tuple(min(255, v + 20) for v in c), width=1)
        if k % 4 == 1:
            for x in range(int(x0) + 6, int(x0 + W / 12), 10): d.line([(x, 0), (x, H_)], fill=tuple(min(255, v + 25) for v in c), width=1)
        d.line([(x0 + W / 12 - 3, 0), (x0 + W / 12 - 3, H_)], fill=tuple(max(0, v - 25) for v in c), width=2)

def wood_fn(im, d):
    W, H_ = im.size; rr = random.Random(2343); d.rectangle([0, 0, W, H_], fill=(110, 76, 48))
    for k in range(0, W, 64):
        d.line([(k, 0), (k, H_)], fill=(80, 54, 34), width=3)
        for j in range(30):
            y = rr.randint(0, H_); d.line([(k + 4, y), (k + 60, y + rr.randint(-6, 6))], fill=rr.choice([(120, 84, 54), (98, 66, 42)]), width=2)

def tailor_shop(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    rr = random.Random(2344)
    uv_box(box('floor', (8, 6, .04), (0, 0, -.02), mat('TLR_Floor', 0xffffff, 0, .45, tex=_tex('tlr_floor.jpg', (512, 512), wood_fn), coat=.4), rt), 1.5)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('TLR_Ceil', 0x6a5e52, 0, .8), rt)
    wm = mat('TLR_Wall', 0x5a6e62, 0, .8)
    for nm, a, b, op in (('w_n', (X0, Y1), (X1, Y1), []), ('w_e', (X1, Y0), (X1, Y1), []), ('w_w', (X0, Y0), (X0, Y1), []), ('w_s', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.3), (2.4, 6.6, .7, 2.5)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('wainscot', (8, .04, 1.0), (0, Y1 - .08, .5), mat('TLR_Wood', 0x5a3a22, 0, .5, coat=.4), rt)
    box('shopglass', (4.2, .02, 1.8), (.5, Y0, 1.6), mat('TLR_Glass', 0xd8e4e8, 0, .05, alpha=.15), rt)
    sign('glass_gold', ['KURO TAILOR', '맞춤 정장 · 수선'], 2.2, .5, (.5, Y0 - .02, 2.2), (30, 36, 34), (214, 176, 90), rt, fs=60, emit=.3, res=(700, 160))
    # cloth racks on north wall
    plane_uv('cloth_wall', 4.4, 1.6, (-1.4, Y1 - .3, 1.95), mat('TLR_Cloth', 0xffffff, 0, .85, tex=_tex('tlr_cloth.jpg', (960, 360), cloth_fn)), rt)
    for z in (1.15, 2.78): box(f'rack_sh{z}', (4.6, .45, .04), (-1.4, Y1 - .3, z), M_walnut(), rt)
    for k in range(12):
        c = ((40, 46, 70), (70, 70, 74), (110, 86, 60), (30, 30, 34), (90, 40, 40), (160, 150, 130))[k % 6]
        cyl(f'bolt{k}', .08, .4, (-3.5 + k * .36, Y1 - .3, 1.17), mat(f'TLR_Bolt{k % 6}', (c[0] << 16) | (c[1] << 8) | c[2], 0, .85), rt, 10, rot=(PI / 2, 0, 0))
    # cutting table
    ctb = node('cuttable', rt, (-1.4, .9, 0))
    box('ctb_top', (2.4, 1.1, .06), (0, 0, .9), mat('TLR_Wood', 0x5a3a22, 0, .5, coat=.4), ctb)
    box('ctb_b', (2.3, 1.0, .82), (0, 0, .43), mat('TLR_Wood', 0x5a3a22, 0, .5, coat=.4), ctb)
    box('ctb_paper', (1.2, .7, .003), (-.4, 0, .935), mat('TLR_Paper', 0xe8dcc0, 0, .7), ctb, rot=(0, 0, .1))
    box('ctb_cloth', (.9, .8, .006), (.6, .05, .936), mat('TLR_Bolt1', 0x464650, 0, .85), ctb, rot=(0, 0, -.15))
    sh = node('shears', ctb, (.3, -.3, .94), (0, 0, .5))
    for s in (-1, 1): box(f'shr{s}', (.25, .015, .005), (.12, s * .006, .005), M_chrome(), sh, rot=(0, 0, s * .08))
    for s in (-1, 1): torus(f'shr_h{s}', .025, .006, (-.04, s * .025, .005), M_blackmatte(), sh, 10, 4)
    box('chalk', (.05, .04, .008), (-.8, -.35, .94), mat('TLR_Chalk', 0xf0f0f0, 0, .9), ctb)
    stick('tape', (-.95, .3, .94), (.95, .32, .94), .004, mat('TLR_Tape', 0xe8c840, 0, .6), ctb, 3)
    # sewing machine
    sm = node('sewing', rt, (2.6, 2.2, 0))
    box('sm_table', (1.2, .6, .05), (0, 0, .75), M_walnut(), sm)
    for sx in (-1, 1): box(f'sm_leg{sx}', (.04, .55, .73), (sx * .55, 0, .37), M_blackmatte(), sm)
    rbox('sm_body', (.45, .18, .1), (0, 0, .82), mat('TLR_Machine', 0x1a1a1c, .3, .3, coat=.8), sm, .03)
    rbox('sm_arm', (.12, .18, .28), (.18, 0, .96), mat('TLR_Machine', 0x1a1a1c, .3, .3, coat=.8), sm, .03)
    rbox('sm_top', (.42, .16, .1), (0, 0, 1.12), mat('TLR_Machine', 0x1a1a1c, .3, .3, coat=.8), sm, .03)
    cyl('sm_wheel', .06, .03, (.24, 0, 1.0), M_chrome(), sm, 14, rot=(0, PI / 2, 0))
    needle = node('needle', sm, (-.17, 0, 1.06))
    stick('sm_needle', (0, 0, 0), (0, 0, -.12), .003, M_chrome(), needle, 3)
    cyl('sm_spool', .02, .05, (0, .05, 1.17), mat('TLR_Thread', 0xc82a2a, 0, .7), sm, 10)
    # fitting area: platform + mirror
    pf = node('platform', rt, (2.6, -.9, 0))
    cyl('pf_disc', .6, .12, (0, 0, 0), mat('TLR_Platform', 0x6a1a22, 0, .7), pf, 28)
    mi = node('mirror', rt, (2.6, .3, 0))
    for k, a in enumerate((-.7, 0, .7)):
        mg = node(f'mi{k}', mi, (.75 * math.sin(a), .75 * math.cos(a) - .75, 0), (0, 0, -a))
        box(f'mi{k}_frame', (.7, .05, 1.9), (0, 0, 1.0), mat('TLR_Gold', 0xc8a050, .8, .3), mg)
        box(f'mi{k}_glass', (.62, .02, 1.82), (0, -.03, 1.0), mat('TLR_Mirror', 0xf0f4f8, 1, .02), mg)
    # dress forms
    for k, (x, y, col) in enumerate(((-3.3, -1.2, 0x2a2e40), (-.4, -1.6, 0x46464c), (3.4, 1.0, 0x6a5440))):
        df = node(f'form{k}', rt, (x, y, 0), (0, 0, rr.uniform(-.5, .5)))
        stick(f'df{k}_pole', (0, 0, 0), (0, 0, 1.0), .02, M_walnut(), df, 6)
        for j in range(3):
            a = j * 2 * PI / 3; stick(f'df{k}_l{j}', (.25 * math.cos(a), .25 * math.sin(a), 0), (0, 0, .25), .015, M_walnut(), df, 5)
        sphere(f'df{k}_torso', .22, (0, 0, 1.3), mat('TLR_Linen', 0xe8dcc8, 0, .8), df, 14, 10, scale=(1.0, .65, 1.6))
        lathe(f'df{k}_jacket', [(.24, 1.0), (.25, 1.3), (.2, 1.58), (.06, 1.66)], (0, 0, 0), mat(f'TLR_Jacket{k}', col, 0, .85, double=True), df, 16, close_top=False, close_bot=False).scale = (1.05, .72, 1)
        for s in (-1, 1): sphere(f'df{k}_sh{s}', .07, (s * .2, 0, 1.6), mat(f'TLR_Jacket{k}', col, 0, .85), df, 8, 6)
        stick(f'df{k}_tape', (-.18, -.15, 1.62), (.05, -.16, 1.1), .006, mat('TLR_Tape', 0xe8c840, 0, .6), df, 3)
    # suit rail
    sr = node('suitrail', rt, (X1 - .45, -1.0, 0), (0, 0, PI / 2))
    for sx in (-1, 1): stick(f'sr_post{sx}', (sx * 1.1, 0, 0), (sx * 1.1, 0, 1.75), .02, M_chrome(), sr, 6)
    stick('sr_bar', (-1.1, 0, 1.75), (1.1, 0, 1.75), .015, M_chrome(), sr, 6)
    for k in range(9):
        c = (0x1a1e2e, 0x2a2a2e, 0x3a3a40, 0x4a3a2a, 0x1a1a1c)[k % 5]
        rbox(f'sr_suit{k}', (.06, .5, .95), (-.95 + k * .24, 0, 1.2), mat(f'TLR_Suit{k % 5}', c, 0, .85), sr, .02)
    ac = node('armchair', rt, (-3.1, -2.2, 0), (0, 0, .6))
    rbox('ac_seat', (.8, .75, .4), (0, 0, .25), mat('TLR_Leather', 0x5a2a16, 0, .35, coat=.5), ac, .08)
    rbox('ac_back', (.8, .2, .7), (0, .3, .7), mat('TLR_Leather', 0x5a2a16, 0, .35, coat=.5), ac, .08)
    for sx in (-1, 1): rbox(f'ac_arm{sx}', (.15, .75, .5), (sx * .38, 0, .45), mat('TLR_Leather', 0x5a2a16, 0, .35, coat=.5), ac, .06)
    lamps = []
    for k, (x, y) in enumerate(((-1.4, .9), (2.6, -.6), (-2.8, -1.8))):
        lg = node(f'lamp{k}', rt, (x, y, H))
        stick(f'lp{k}_c', (0, 0, 0), (0, 0, -.8), .005, mat('TLR_Brass', 0xc8a050, .8, .3), lg, 3)
        lathe(f'lp{k}_shade', [(.04, 0), (.22, -.22)], (0, 0, -.8), mat('TLR_Brass', 0xc8a050, .8, .3, double=True), lg, 16, close_top=False)
        sphere(f'lp{k}_b', .05, (0, 0, -.95), glow('TLR_Bulb', 0xffc890, 40), lg, 8, 6)
        lamps.append(lg)
    lights = node('lights', rt)
    for k in range(6): box(f'spot{k}', (.3, .3, .03), (-2.5 + (k % 3) * 2.5, 2.0 - (k // 3) * 3.2, H - .03), glow('TLR_Spot', 0xfff0d8, 28), lights)
    lights.scale = OFF
    D_ = 6.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(needle, 'needle', 'location', [(t / 40, (-.17, 0, 1.06 - .02 * (t % 2))) for t in range(241)], linear=True)
    clip(pf, 'platform', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (4.0, (0, 0, 2 * PI)), (D_, (0, 0, 2 * PI))])
    for i, lg in enumerate(lamps): clip(lg, 'lamps', 'rotation_euler', [(t / 10, (.03 * math.sin(t / 10 * 1.3 + i), .02 * math.sin(t / 10 * 1.8 + i), 0)) for t in range(61)])
    return rt

for f in (post_office, tailor_shop): f.keep_origin = True
ASSETS = {'ka_set_post_office': post_office, 'ka_set_tailor_shop': tailor_shop}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
