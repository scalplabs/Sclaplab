"""Walk-in sets: a biotech laboratory, and a crisis situation room.
ka_set_biolab: KURO BIOTECH lab 3 (about 9 x 7 m): two island benches with black epoxy tops and reagent shelves,
  microscopes, pipettes, test-tube racks with coloured samples, beakers and flasks, a centrifuge, a fume hood with a
  glass sash, a biosafety cabinet, an ultra-low freezer, an eyewash station and a formula whiteboard.
  Clips: 'illuminate', 'sash' (fume hood sash rises), 'uv' (cabinet UV lamp glows).
ka_set_situation: KURO 위기관리상황실 (about 12 x 8 m): a 3 x 2 video wall (map, CCTV grid, graphs, news), two curved
  operator desk rows with triple monitors, a central conference table with chairs, a row of world clocks, red alert
  beacons and dim blue lighting.  Clips: 'illuminate', 'alert' (red beacons and wall alarm frame flash), 'wall'
  (the map screen switches to a red alert screen).
All names fictional (KURO).  run: python3 a_set_lab_situation.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def M_glass(): return mat('LB_Glass', 0xffffff, 0, .02, transm=1, alpha=.25)

def microscope(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_base', (.2, .26, .04), (0, 0, .02), mat('LB_White', 0xf0f0ee, 0, .4), g, .01)
    rbox(f'{name}_arm', (.06, .06, .3), (0, .08, .19), mat('LB_White', 0xf0f0ee, 0, .4), g, .02, rot=(.25, 0, 0))
    box(f'{name}_stage', (.14, .12, .015), (0, -.02, .14), M_blackmatte(), g)
    cyl(f'{name}_head', .04, .1, (0, .0, .34), M_blackmatte(), g, 12, rot=(.8, 0, 0))
    for sx in (-1, 1): stick(f'{name}_ocu{sx}', (sx * .02, -.03, .37), (sx * .03, -.1, .43), .012, M_blackmatte(), g, 8)
    for q in range(3): stick(f'{name}_obj{q}', (-.02 + q * .02, -.02, .26), (-.02 + q * .02, -.02, .2), .007, M_chrome(), g, 6)
    return g

def lab_bench(name, parent, loc, rz=0):
    g = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_cab', (3.0, 1.4, .86), (0, 0, .43), mat('LB_Cab', 0xe4e6e8, 0, .5), g)
    box(f'{name}_top', (3.1, 1.5, .04), (0, 0, .88), mat('LB_Epoxy', 0x141416, 0, .25, coat=.6), g)
    for sx in (-1.2, 0, 1.2): stick(f'{name}_post{sx}', (sx, 0, .9), (sx, 0, 1.75), .02, M_satin(), g, 8)
    for z in (1.3, 1.7): box(f'{name}_shelf{z}', (2.8, .32, .02), (0, 0, z), mat('LB_Shelf', 0xd8dcdf, .6, .35), g)
    r = random.Random(len(name))
    for q in range(14):
        c = r.choice((0x3a7ad8, 0xd83a3a, 0xf0c020, 0x30a060, 0xe8e8e8, 0x8a4ad0))
        h = r.uniform(.12, .22)
        lathe(f'{name}_bottle{q}', [(0, 0), (.04, 0), (.04, h * .75), (.015, h * .85), (.015, h), (0, h)], (-1.3 + q * .2, r.uniform(-.08, .08), 1.31), mat(f'LB_Reag{c:06x}', c, 0, .2, coat=.6, transm=.3), g, 12)
    return g

def tube_rack(name, parent, loc):
    g = node(name, parent, loc)
    box(f'{name}_rack', (.3, .1, .06), (0, 0, .03), mat('LB_RackBlue', 0x2a6ad8, 0, .4), g)
    for q in range(8):
        c = (0xd82a2a, 0xf0c020, 0x30c060, 0x3a8ae8)[q % 4]
        cyl(f'{name}_t{q}', .011, .12, (-.12 + q * .034, 0, .09), M_glass(), g, 10)
        cyl(f'{name}_l{q}', .009, .06, (-.12 + q * .034, 0, .065), mat(f'LB_Sample{c:06x}', c, 0, .2, emit=c, emit_s=.3, transm=.4), g, 10)
    return g

def biolab(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3.5, 3.5, 3.0
    box('floor', (9, 7, .04), (0, 0, -.02), mat('LB_Floor', 0xd8dcdc, 0, .3, coat=.6), rt)
    box('ceiling', (9, 7, .04), (0, 0, H + .02), mat('LB_Ceil', 0xf0f2f2, 0, .8), rt)
    wm = mat('LB_Wall', 0xeef0f0, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    box('stripe', (9, .01, .1), (0, Y1 - .076, 1.2), mat('LB_Stripe', 0x1a8ad0, 0, .4), rt)
    b1 = lab_bench('bench_a', rt, (-1.5, -.6, 0)); b2 = lab_bench('bench_b', rt, (2.0, -.6, 0))
    microscope('scope_a', b1, (-.8, -.4, .9)); microscope('scope_b', b1, (.4, -.45, .9), .3)
    tube_rack('rack_a', b1, (1.0, -.4, .9)); tube_rack('rack_b', b2, (-.8, -.45, .9))
    for q, x in enumerate((-.2, .3, .8)):
        lathe(f'beaker{q}', [(0, 0), (.04 + q * .01, 0), (.045 + q * .01, .12), (.05 + q * .01, .125), (0, .125)], (x, -.45, .9), M_glass(), b2, 16)
        cyl(f'beaker_liq{q}', .038 + q * .01, .05 + q * .02, (x, -.45, .93 + q * .01), mat(f'LB_Liq{q}', (0x40c0ff, 0x60ff90, 0xffa040)[q], 0, .1, transm=.5, emit=(0x40c0ff, 0x60ff90, 0xffa040)[q], emit_s=.5), b2, 14)
    lathe('flask', [(0, 0), (.09, 0), (.1, .04), (.03, .18), (.02, .26), (0, .26)], (1.2, -.4, .9), M_glass(), b2, 18)
    for q in range(3): stick(f'pipette{q}', (-1.2 + q * .06, -.5, .92), (-1.15 + q * .06, -.45, 1.15), .008, mat('LB_Pip', 0xf0f0f0, 0, .4), b1, 6)
    cf = node('centrifuge', b2, (.3, .3, .9))
    rbox('cf_body', (.4, .45, .3), (0, 0, .15), mat('LB_White', 0xf0f0ee, 0, .4), cf, .05)
    box('cf_panel', (.25, .01, .08), (0, -.226, .2), glow('LB_Panel', 0x40c0ff, 2), cf)
    # fume hood on back wall
    fh = node('fumehood', rt, (-2.6, Y1 - .5, 0))
    box('fh_body', (1.8, .8, .9), (0, 0, .45), mat('LB_Cab', 0xe4e6e8, 0, .5), fh)
    box('fh_top', (1.8, .8, .04), (0, 0, .92), mat('LB_Epoxy', 0x141416, 0, .25, coat=.6), fh)
    for sx in (-1, 1): box(f'fh_side{sx}', (.08, .8, 1.3), (sx * .86, 0, 1.59), mat('LB_White', 0xf0f0ee, 0, .4), fh)
    box('fh_back', (1.8, .05, 1.3), (0, .38, 1.59), mat('LB_White', 0xf0f0ee, 0, .4), fh)
    box('fh_hood', (1.8, .8, .45), (0, 0, 2.47), mat('LB_White', 0xf0f0ee, 0, .4), fh)
    sash = node('fh_sash', fh, (0, -.38, 1.25))
    box('fh_glass', (1.6, .02, .7), (0, 0, 0), M_glass(), sash)
    box('fh_handle', (1.6, .05, .04), (0, -.02, -.34), M_satin(), sash)
    lathe('fh_flask', [(0, 0), (.08, 0), (.09, .03), (.025, .16), (.02, .22), (0, .22)], (.3, 0, .94), M_glass(), fh, 16)
    # biosafety cabinet
    bs = node('bsc', rt, (.8, Y1 - .5, 0))
    box('bs_body', (1.6, .8, .85), (0, 0, .425), mat('LB_Cab', 0xe4e6e8, 0, .5), bs)
    box('bs_box', (1.6, .8, 1.2), (0, 0, 1.45), mat('LB_White', 0xf0f0ee, 0, .4), bs)
    box('bs_open', (1.4, .02, .5), (0, -.41, 1.2), mat('LB_Dark', 0x2a2e30, 0, .5), bs)
    box('bs_sash', (1.45, .02, .5), (0, -.43, 1.6), M_glass(), bs)
    uv = node('bs_uv', bs)
    box('bs_uvglow', (1.3, .02, .4), (0, -.39, 1.2), glow('LB_UV', 0x8a40ff, 8), uv)
    uv.scale = OFF
    sign('lb_bsc', ['BIOSAFETY CLASS II'], .8, .1, (0, -.405, 1.97), (240, 240, 238), (30, 60, 90), bs, res=(500, 62), emit=0)
    # freezer, eyewash, whiteboard
    fz = node('freezer', rt, (X1 - .5, 1.8, 0), (0, 0, -PI / 2))
    rbox('fz_body', (.9, .8, 1.9), (0, 0, .95), mat('LB_White', 0xf0f0ee, 0, .4), fz, .03)
    box('fz_disp', (.2, .01, .08), (.25, -.405, 1.6), glow('LB_Disp', 0xff4030, 3), fz)
    sign('lb_fz', ['-80°C'], .2, .07, (.25, -.407, 1.6), (20, 10, 10), (255, 70, 50), fz, res=(200, 70), emit=4)
    box('fz_handle', (.03, .04, .5), (-.35, -.42, 1.2), M_satin(), fz)
    sign('lb_bio', ['☣ BIOHAZARD'], .3, .1, (0, -.405, 1.75), (250, 210, 30), (20, 20, 20), fz, res=(300, 100), emit=0)
    ew = node('eyewash', rt, (X0 + .3, 2.4, 0), (0, 0, PI / 2))
    stick('ew_pipe', (0, 0, 0), (0, 0, 1.1), .03, mat('LB_Green', 0x20a040, .3, .4), ew, 8)
    lathe('ew_bowl', [(0, 0), (.15, .05), (.14, .06), (0, .02)], (0, -.12, 1.1), mat('LB_Green', 0x20a040, .3, .4), ew, 16)
    box('whiteboard', (2.2, .03, 1.1), (X0 + .09, -1.0, 1.6), mat('LB_WB', 0xfafafa, 0, .2, coat=.5), rt, rot=(0, 0, PI / 2))
    sign('lb_wb', ['C6H12O6 + 6O2 → 6CO2', 'KX-07 반응률 92.4%', 'n=48  p<0.01'], 2.0, .9, (X0 + .107, -1.0, 1.6), (250, 250, 250), (30, 60, 160), rt, rot=(0, 0, PI / 2), res=(1000, 450), emit=0)
    sign('lb_name', ['KURO BIOTECH  LAB 3'], 2.6, .3, (2.6, Y0 + .077, 2.5), (240, 242, 242), (20, 100, 170), rt, rot=(0, 0, PI), res=(1100, 127), emit=0)
    lights = node('lights', rt)
    for x in (-3, -1, 1, 3):
        for y in (-2, .5, 2.5): box(f'pan{x}{y}', (1.1, .55, .03), (x, y, H - .03), glow('LB_Panel2', 0xf4faff, 6), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    p = tuple(sash.location)
    clip(sash, 'sash', 'location', [(0, p), (.4, p), (2.0, (p[0], p[1], p[2] + .5)), (D_, (p[0], p[1], p[2] + .5))])
    sash.location = p
    clip(uv, 'uv', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.65, OFF), (.8, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

def screen_tex(kind):
    def fn(im, d):
        W, H_ = im.size; r = random.Random(hash(kind) % 1000)
        if kind == 'map':
            d.rectangle([0, 0, W, H_], fill=(6, 18, 34))
            for q in range(40): d.line([(0, q * H_ / 40), (W, q * H_ / 40)], fill=(14, 40, 70))
            for q in range(70): d.line([(q * W / 70, 0), (q * W / 70, H_)], fill=(14, 40, 70))
            d.polygon([(W * .45, H_ * .1), (W * .62, H_ * .2), (W * .66, H_ * .55), (W * .58, H_ * .9), (W * .44, H_ * .85), (W * .4, H_ * .5)], outline=(60, 200, 255), fill=(10, 50, 80), width=4)
            for q in range(6):
                x, y = W * r.uniform(.44, .62), H_ * r.uniform(.2, .8)
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 200, 60)); d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=(255, 200, 60), width=2)
            d.text((30, 30), 'SECTOR MAP  LIVE', font=ImageFont.truetype(FB, 30), fill=(120, 220, 255))
        elif kind == 'alert':
            d.rectangle([0, 0, W, H_], fill=(90, 0, 0))
            d.rectangle([20, 20, W - 20, H_ - 20], outline=(255, 60, 40), width=14)
            d.text((W / 2, H_ / 2 - 30), '경보 발령', font=ImageFont.truetype(FK, 110), fill=(255, 230, 220), anchor='mm')
            d.text((W / 2, H_ / 2 + 80), 'LEVEL 3  ALERT', font=ImageFont.truetype(FB, 50), fill=(255, 160, 140), anchor='mm')
        elif kind == 'cctv':
            d.rectangle([0, 0, W, H_], fill=(0, 0, 0))
            for i in range(3):
                for j in range(3):
                    x0, y0 = i * W / 3 + 4, j * H_ / 3 + 4; x1, y1 = x0 + W / 3 - 8, y0 + H_ / 3 - 8
                    g = r.randint(40, 90); d.rectangle([x0, y0, x1, y1], fill=(g, g + 6, g))
                    for q in range(5):
                        bx = r.uniform(x0, x1 - 40); by = r.uniform(y0 + 20, y1 - 20)
                        d.rectangle([bx, by, bx + r.uniform(20, 60), by + r.uniform(10, 40)], fill=(g + 30, g + 30, g + 26))
                    d.text((x0 + 8, y0 + 6), f'CAM {i * 3 + j + 1:02d}', font=ImageFont.truetype(FB, 18), fill=(255, 255, 255))
        elif kind == 'graph':
            d.rectangle([0, 0, W, H_], fill=(8, 12, 20))
            pts = []; v = H_ * .6
            for q in range(60): v += r.uniform(-25, 25); pts.append((40 + q * (W - 80) / 59, max(60, min(H_ - 40, v))))
            d.line(pts, fill=(80, 255, 140), width=4)
            for q in range(8): d.rectangle([60 + q * 110, H_ - 40 - r.uniform(40, 200), 120 + q * 110, H_ - 40], fill=(40, 120, 220))
            d.text((30, 20), 'TRAFFIC / SIGNAL', font=ImageFont.truetype(FB, 28), fill=(200, 220, 255))
        else:
            d.rectangle([0, 0, W, H_], fill=(20, 30, 60))
            d.rectangle([0, H_ - 90, W, H_], fill=(200, 30, 30))
            d.text((30, H_ - 45), 'KURO 뉴스 속보  도심 정전 확산', font=ImageFont.truetype(FK, 44), fill=(255, 255, 255), anchor='lm')
            d.rectangle([60, 60, W * .6, H_ - 130], fill=(60, 70, 90))
    return fn

def situation(rt):
    X0, X1, Y0, Y1, H = -6, 6, -4, 4, 3.6
    box('floor', (12, 8, .04), (0, 0, -.02), mat('ST_Floor', 0x1e2228, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.6), rt)
    box('ceiling', (12, 8, .04), (0, 0, H + .02), mat('ST_Ceil', 0x14161a, 0, .8), rt)
    wm = mat('ST_Wall', 0x24282e, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(10.4, 11.4, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.15)
    # video wall 3 x 2 on back wall
    vw = node('videowall', rt, (0, Y1 - .1, 0))
    box('vw_frame', (7.6, .08, 3.0), (0, .02, 2.0), M_blackmatte(), vw)
    kinds = [['map', 'cctv', 'graph'], ['news', 'cctv2', 'graph2']]
    for j in range(2):
        for i in range(3):
            k = kinds[j][i]; base = k.rstrip('2')
            x = -2.5 + i * 2.5; z = 2.75 - j * 1.45
            plane_uv(f'vw_scr{i}{j}', 2.45, 1.4, (x, -.025, z), mat(f'ST_Scr_{k}', 0xffffff, 0, .4, emit_tex=_tex(f'st_{k}.jpg', (960, 548), screen_tex(base if base != 'cctv' or k == 'cctv' else 'cctv')), emit_s=2.5, tex=f'st_{k}.jpg'), vw)
    alert_scr = node('alert_scr', vw)
    plane_uv('vw_alert', 2.45, 1.4, (-2.5, -.03, 2.75), mat('ST_Scr_alert', 0xffffff, 0, .4, emit_tex=_tex('st_alert.jpg', (960, 548), screen_tex('alert')), emit_s=3, tex='st_alert.jpg'), alert_scr)
    alert_scr.scale = OFF
    # clocks
    for q, (city, t) in enumerate((('서울', '14:32'), ('워싱턴', '00:32'), ('런던', '05:32'), ('베이징', '13:32'))):
        sign(f'st_clock{q}', [t, city], .8, .4, (-3.0 + q * 2.0, Y1 - .1, 3.42) if False else (-2.4 + q * 1.6, Y1 - .075, 3.4), (8, 10, 14), (255, 80, 60) if q == 0 else (230, 230, 230), rt, res=(400, 200), emit=4)
    # operator desk rows (curved), facing +y
    for row, (y, R) in enumerate(((-.6, 7.5), (-2.2, 9.0))):
        for k in range(5):
            a = (k - 2) * .16
            cx, cy = R * math.sin(a), y - R * (1 - math.cos(a))
            dg = node(f'desk{row}{k}', rt, (cx, cy, 0), (0, 0, -a))
            box(f'dk{row}{k}_top', (1.4, .75, .05), (0, 0, .75), mat('ST_Desk', 0x2a2e34, .3, .4), dg)
            box(f'dk{row}{k}_front', (1.4, .04, .7), (0, -.36, .37), mat('ST_DeskF', 0x1a1e24, .3, .5), dg)
            for m_ in range(3):
                mx = -.45 + m_ * .45
                box(f'dk{row}{k}_mon{m_}', (.42, .03, .26), (mx, .2, 1.05), M_blackgloss(), dg, rot=(0, 0, (m_ - 1) * -.3))
                box(f'dk{row}{k}_scr{m_}', (.4, .005, .24), (mx, .184, 1.05), glow(f'ST_Mon{(row + k + m_) % 3}', (0x3a8aff, 0x30d080, 0xffa030)[(row + k + m_) % 3], 1.8), dg, rot=(0, 0, (m_ - 1) * -.3))
                stick(f'dk{row}{k}_stand{m_}', (mx, .21, .78), (mx, .21, .92), .015, M_satin(), dg, 6)
            box(f'dk{row}{k}_kb', (.4, .14, .02), (0, -.15, .785), M_blackmatte(), dg)
            exec_chair(f'op_chair{row}{k}', dg, (0, -.75, 0), PI, 0x1a1410, 1.1)
    # conference table at back of room (near front wall)
    ct = node('conf', rt, (0, -3.0, 0))
    rbox('ct_top', (4.0, 1.4, .06), (0, 0, .75), M_walnut(), ct, .02)
    box('ct_base', (3.0, .5, .72), (0, 0, .36), M_blackmatte(), ct)
    for q in range(4):
        for sy in (-1, 1): exec_chair(f'ct_chair{q}{sy}', ct, (-1.5 + q, sy * 1.0, 0), PI if sy < 0 else 0, 0x1a1410, 1.15) if not (sy < 0) else None
    sign('st_name', ['KURO 위기관리상황실'], 3.0, .35, (-4.0, Y1 - .075, 3.0) if False else (X0 + .077, 0, 3.0), (20, 24, 30), (200, 220, 255), rt, rot=(0, 0, PI / 2), res=(1100, 128), emit=2)
    alert = node('alert', rt)
    for x in (-5.5, 5.5):
        cyl(f'beacon_b{x}', .1, .05, (x, Y1 - .15, 3.2), M_satin(), rt, 12, rot=(PI / 2, 0, 0))
        sphere(f'beacon{x}', .12, (x, Y1 - .25, 3.2), glow('ST_Beacon', 0xff1a10, 35), alert, 12, 8)
    box('alarm_top', (7.8, .03, .05), (0, Y1 - .16, 3.55), glow('ST_Alarm', 0xff2010, 14), alert)
    box('alarm_bot', (7.8, .03, .05), (0, Y1 - .16, .45), glow('ST_Alarm', 0xff2010, 14), alert)
    alert.scale = OFF
    lights = node('lights', rt)
    for x in (-4, 0, 4):
        for y in (-3, -1, 1.5): cyl(f'dl{x}{y}', .1, .02, (x, y, H - .01), glow('ST_Down', 0xc8dcff, 150), lights, 16)
    for x in (X0 + .09, X1 - .09): box(f'cove{x}', (.03, 7.6, .04), (x, 0, H - .1), glow('ST_Cove', 0x3a7aff, 10), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(alert, 'alert', 'scale', [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i / 6 for i in range(25)]])
    clip(alert_scr, 'wall', 'scale', [(0, OFF), (1.5, OFF), (1.55, (1, 1, 1)), (D_, (1, 1, 1))])
    return rt

for f in (biolab, situation): f.keep_origin = True
ASSETS = {'ka_set_biolab': biolab, 'ka_set_situation': situation}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
