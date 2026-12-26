"""Sets: an apartment ground-floor entrance lobby and a school corridor.
ka_set_apt_lobby: KURO 하이츠 101동 공동현관 (9 x 6 m): glass auto doors with a door-entry panel, a wall of
  mailboxes, two lift doors with floor indicators and call buttons, a notice board, a parcel locker, a security desk,
  a bench, stone floor and wall panels, a stroller and a doormat.  Clips: 'illuminate', 'doors' (auto doors slide
  open), 'lift' (lift doors open after the floor count), 'panel' (the entry panel lights up).
ka_set_school_hall: KURO 고등학교 2층 복도 (24 x 3.2 m): a long corridor with classroom doors and room plates,
  window sills, wall lockers, a notice board, a water fountain, fire hydrant cabinet, a trophy case, waxed floor
  and fluorescent lights.  Clips: 'illuminate', 'door' (a classroom door slides open), 'flicker' (one tube
  flickers), 'curtain' (window curtains sway).
All names fictional (KURO).  run: python3 a_set_aptlobby_schoolhall.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def notice_fn(kind):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(200, 170, 120) if kind == 'cork' else (40, 70, 140)); r = random.Random(len(kind))
        items = (('관리비 고지 안내', (250, 250, 246)), ('엘리베이터 점검 12/28', (250, 240, 180)), ('분리수거 요일 변경', (220, 240, 250)), ('층간소음 자제 부탁', (250, 220, 220)), ('주차 스티커 발급', (230, 250, 220))) if kind == 'cork' else \
                (('수행평가 일정', (250, 250, 246)), ('동아리 모집', (250, 240, 180)), ('급식 메뉴표', (220, 240, 250)), ('봉사활동 안내', (250, 220, 220)), ('수능 D-100', (250, 250, 160)))
        for i, (t, c) in enumerate(items):
            x, y = 20 + (i % 3) * (W / 3), 20 + (i // 3) * (H_ / 2)
            d.rectangle([x, y, x + W / 3 - 40, y + H_ / 2 - 40], fill=c)
            d.text((x + 10, y + 12), t, font=ImageFont.truetype(FK, 22), fill=(30, 30, 30))
            for l in range(4): d.line([(x + 10, y + 50 + l * 20), (x + W / 3 - 60, y + 50 + l * 20)], fill=(160, 160, 160), width=2)
            d.ellipse([x + (W / 3 - 40) / 2 - 6, y - 6, x + (W / 3 - 40) / 2 + 6, y + 6], fill=(220, 30, 30))
    return fn

def floor_ind_fn(v):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(8, 8, 10)); d.text((W / 2, H_ / 2), v, font=ImageFont.truetype(FK, 70), fill=(255, 120, 40), anchor='mm')
    return fn

def apt_lobby(rt):
    X0, X1, Y0, Y1, H = -4.5, 4.5, -3, 3, 3.2
    rr = random.Random(189)
    uv_box(box('floor', (9, 6, .04), (0, 0, -.02), mat('AL_Floor', 0xffffff, 0, .2, tex='marble_white_col.jpg', coat=.9), rt), 1.5)
    box('ceiling', (9, 6, .04), (0, 0, H + .02), mat('AL_Ceil', 0xf2f0ea, 0, .8), rt)
    stone = mat('AL_Wall2', 0xe8e0d0, 0, .35, tex='marble_white_col.jpg', coat=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(2.6, 3.8, 0, 2.3), (5.2, 6.4, 0, 2.3)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(2.9, 6.1, 0, 2.6)])):
        wall(nm, a, b, rt, op, z1=H, m=stone, t=.2)
    for o in list(rt.children):
        if o.name.startswith('w_') and o.type == 'MESH': uv_box(o, 1.5)
    # auto doors
    gl = mat('AL_Glass', 0xe8f0f4, 0, .03, transm=.95, alpha=.15, double=True)
    doors = []
    for sx in (-1, 1):
        dg = node(f'auto_door{sx}', rt, (sx * .8, Y0, 0))
        box(f'ad{sx}_glass', (1.58, .03, 2.55), (0, 0, 1.3), gl, dg); box(f'ad{sx}_frame', (1.6, .05, .06), (0, 0, 2.58), M_satin(), dg); box(f'ad{sx}_frame_b', (1.6, .05, .06), (0, 0, .03), M_satin(), dg)
        box(f'ad{sx}_edge', (.05, .05, 2.6), (-sx * .78, 0, 1.3), M_satin(), dg)
        doors.append((dg, sx))
    box('door_header', (3.4, .25, .35), (0, Y0, 2.75), M_satin(), rt)
    sign('bldg_sign', ['KURO 하이츠 101동'], 2.4, .3, (0, Y0 - .13, 3.0), (40, 40, 44), (230, 210, 160), rt, res=(960, 120), emit=.4)
    pn = node('entry_panel', rt, (2.2, Y0 + .12, 1.35))
    rbox('pn_body', (.28, .05, .45), (0, 0, 0), M_satin(), pn, .02)
    pn_scr = node('pn_scr', pn, (0, -.028, .1)); box('pn_scr_b', (.2, .002, .12), (0, 0, 0), glow('AL_Panel', 0x8ac8ff, 4), pn_scr)
    for q in range(12): box(f'pn_key{q}', (.04, .01, .03), (-.06 + (q % 3) * .06, -.03, -.03 - (q // 3) * .045), mat('AL_Key', 0xd8d8d8, .3, .4), pn)
    # mailboxes on left wall
    for r_ in range(5):
        for c in range(8):
            y = -2.2 + c * .4; z = .6 + r_ * .32
            box(f'mb{r_}{c}', (.03, .38, .3), (X0 + .12, y, z), mat('AL_MB', 0xb8bcc0, .7, .35), rt)
            box(f'mb{r_}{c}_slot', (.005, .2, .02), (X0 + .136, y, z + .08), M_blackmatte(), rt)
            sign(f'mb{r_}{c}_no', [f'{(5 - r_) * 100 + c + 1}'], .14, .05, (X0 + .14, y, z - .06), (240, 240, 236), (30, 30, 30), rt, rot=(0, 0, PI / 2), res=(140, 50), emit=0)
            if rr.random() < .25: box(f'mb{r_}{c}_flyer', (.005, .12, .08), (X0 + .14, y + .05, z + .14), mat('AL_Flyer', 0xf0d060, 0, .7), rt)
    # lifts on the back wall
    lifts = []
    for k, xc in enumerate((-1.3, 1.3)):
        for sx in (-1, 1): box(f'lift{k}_jamb{sx}', (.1, .1, 2.4), (xc + sx * .65, Y1 - .12, 1.2), mat('AL_LiftFrame', 0xc8ccd0, .8, .25), rt)
        box(f'lift{k}_head', (1.4, .1, .1), (xc, Y1 - .12, 2.35), mat('AL_LiftFrame', 0xc8ccd0, .8, .25), rt)
        box(f'lift{k}_cabback', (1.4, .02, 2.3), (xc, Y1 + 1.5, 1.15), mat('AL_CabMirror', 0xd8dcde, 1.0, .05), rt)
        for sx in (-1, 1): box(f'lift{k}_cabside{sx}', (.02, 1.4, 2.3), (xc + sx * .7, Y1 + .8, 1.15), mat('AL_CabSide', 0xb8a890, .6, .3), rt)
        box(f'lift{k}_cabfloor', (1.4, 1.4, .02), (xc, Y1 + .8, .01), mat('AL_CabFloor', 0x3a3a3e, 0, .4), rt)
        box(f'lift{k}_cabceil', (1.4, 1.4, .02), (xc, Y1 + .8, 2.3), glow('AL_CabLight', 0xfff4e0, 8), rt)
        stick(f'lift{k}_rail', (xc - .6, Y1 + 1.45, .9), (xc + .6, Y1 + 1.45, .9), .015, M_chrome(), rt, 6)
        ld = []
        for sx in (-1, 1):
            dg = node(f'lift{k}_door{sx}', rt, (xc + sx * .3, Y1 - .05, 0))
            box(f'lift{k}_d{sx}', (.6, .03, 2.28), (0, 0, 1.14), mat('AL_LiftDoor', 0xd0d4d8, .9, .2), dg)
            ld.append((dg, sx, xc))
        lifts.append(ld)
        inds = []
        for v, t in enumerate(('3', '2', '1')):
            p = plane_uv(f'lift{k}_ind{v}', .3, .16, (xc, Y1 - .18, 2.55), mat(f'AL_Ind{v}', 0xffffff, 0, .3, tex=_tex(f'al_ind{v}.jpg', (180, 96), floor_ind_fn(t)), emit=0xffffff, emit_s=2, emit_tex=True), rt)
            inds.append(p)
        lifts[-1].append(inds)
        for q in range(2): cyl(f'lift{k}_btn{q}', .025, .02, (xc + .9, Y1 - .12, 1.1 + q * .1), mat('AL_Btn', 0xf0f0f0, .2, .3, emit=0xffd090, emit_s=.5), rt, 12, rot=(PI / 2, 0, 0))
    # notice, parcel locker, desk, bench, stroller
    plane_uv('notice', 1.4, .9, (X1 - .11, -1.2, 1.6), mat('AL_Notice', 0xffffff, 0, .7, tex=_tex('al_notice.jpg', (700, 450), notice_fn('cork'))), rt, rot=(0, 0, -PI / 2))
    pl = node('parcel_locker', rt, (X1 - .35, 1.4, 0))
    box('pl_body', (.5, 1.6, 1.9), (0, 0, .95), mat('AL_Locker', 0x2a5aa8, .3, .4), pl)
    for q in range(12): box(f'pl_door{q}', (.01, .5, .4), (-.255, -.55 + (q % 3) * .55, .3 + (q // 3) * .45), mat('AL_LockerDoor', 0x3a6ab8, .3, .4), pl)
    sign('pl_sign', ['KURO 택배함'], .9, .2, (-.256, 0, 1.95), (42, 90, 168), (255, 255, 255), pl, rot=(0, 0, -PI / 2), res=(450, 100), emit=.3)
    box('sec_desk', (1.2, .5, 1.0), (-3.0, -2.3, .5), M_walnut(), rt)
    rbox('sec_mon', (.4, .04, .28), (-3.0, -2.15, 1.18), M_blackgloss(), rt, .01)
    box('bench', (1.4, .4, .06), (X1 - .4, -2.3, .45), M_walnut(), rt, rot=(0, 0, PI / 2))
    for sy in (-1, 1): box(f'bench_leg{sy}', (.35, .06, .42), (X1 - .4, -2.3 + sy * .6, .21), M_satin(), rt)
    sg = node('stroller', rt, (-1.5, -1.6, 0), (0, 0, .5))
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'st_w{sx}{sy}', .09, (sx * .22, sy * .3, .09), M_blackmatte(), sg, 10, 6, scale=(.4, 1, 1))
    rbox('st_seat', (.45, .6, .35), (0, 0, .55), mat('AL_Stroller', 0x5a7a9a, 0, .6, ntex='fabric_gray_nrm.jpg'), sg, .08)
    stick('st_handle', (-.2, .35, .6), (-.2, .45, 1.05), .015, M_satin(), sg, 6); stick('st_handle2', (.2, .35, .6), (.2, .45, 1.05), .015, M_satin(), sg, 6)
    box('doormat', (2.6, 1.2, .02), (0, Y0 + .8, .01), mat('AL_Mat', 0x3a3a3e, 0, .95, ntex='carpet_gray_nrm.jpg'), rt)
    lights = node('lights', rt)
    for x in (-3, -1, 1, 3):
        for y in (-1.5, 1.0): cyl(f'dl{x}{y}', .1, .02, (x, y, H - .02), glow('AL_Down', 0xfff2e0, 16), lights, 16)
    lights.scale = OFF; pn_scr.scale = OFF
    D_ = 5.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for dg, sx in doors:
        clip(dg, 'doors', 'location', [(0, (sx * .8, Y0, 0)), (.5, (sx * .8, Y0, 0)), (1.4, (sx * 2.2, Y0, 0)), (3.5, (sx * 2.2, Y0, 0)), (4.4, (sx * .8, Y0, 0)), (D_, (sx * .8, Y0, 0))])
    clip(pn_scr, 'panel', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    ld = lifts[0]; inds = ld[2]
    for v, p in enumerate(inds):
        if v: p.scale = OFF
        t0 = v * .8
        ks = [(0, (1, 1, 1) if v == 0 else OFF)] + ([(t0 - .01, OFF), (t0, (1, 1, 1))] if v else []) + ([(t0 + .8, (1, 1, 1)), (t0 + .81, OFF), (D_, OFF2)] if v < 2 else [(D_, (1, 1, 1))])
        clip(p, 'lift', 'scale', ks)
    for dg, sx, xc in ld[:2]:
        clip(dg, 'lift', 'location', [(0, (xc + sx * .3, Y1 - .05, 0)), (2.4, (xc + sx * .3, Y1 - .05, 0)), (3.2, (xc + sx * .88, Y1 - .05, 0)), (D_, (xc + sx * .88, Y1 - .05, 0))])
    for p in lifts[1][2][1:]: p.scale = OFF
    return rt

def school_hall(rt):
    L, Wd, H = 24.0, 3.2, 3.0
    X0, X1, Y0, Y1 = -L / 2, L / 2, -Wd / 2, Wd / 2
    rr = random.Random(1892)
    uv_box(box('floor', (L, Wd, .04), (0, 0, -.02), mat('SH_Floor', 0xffffff, 0, .15, tex=_tex('sh_floor.jpg', (512, 512), tile_tex((200, 196, 180), (170, 166, 150), 4)), coat=.9), rt), 1.0)
    box('ceiling', (L, Wd, .04), (0, 0, H + .02), mat('SH_Ceil', 0xeeeee8, 0, .9), rt)
    wm = mat('SH_Wall', 0xf0eee4, 0, .8)
    doors_s = [(1.5 + k * 6.0, 2.5 + k * 6.0, 0, 2.2) for k in range(4)] + [(4.6 + k * 6.0, 5.6 + k * 6.0, 0, 2.2) for k in range(4)]
    wins = [(1.0 + k * 3.0, 3.0 + k * 3.0, 1.0, 2.5) for k in range(8)]
    for nm, a, b, op in (('w_class', (X0, Y1), (X1, Y1), doors_s), ('w_win', (X0, Y0), (X1, Y0), wins), ('w_end0', (X0, Y0), (X0, Y1), []), ('w_end1', (X1, Y0), (X1, Y1), [(.6, 2.6, 0, 2.4)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.2)
    box('wain_c', (L, .02, 1.0), (0, Y1 - .11, .5), mat('SH_Wain', 0x7a9a8a, 0, .6), rt)
    box('wain_w', (L, .02, 1.0), (0, Y0 + .11, .5), mat('SH_Wain', 0x7a9a8a, 0, .6), rt)
    for k in range(8):
        x = X0 + 2.0 + k * 3.0
        box(f'win{k}', (2.0, .02, 1.5), (x, Y0, 1.75), mat('SH_Glass', 0xdcecf8, 0, .03, transm=.9, alpha=.2), rt)
        box(f'win{k}_mull', (.04, .06, 1.5), (x, Y0, 1.75), M_satin(), rt)
        box(f'sill{k}', (2.0, .25, .04), (x, Y0 + .2, 1.0), mat('SH_Sill', 0xd8d4c8, 0, .5), rt)
    curts = []
    for k in range(4):
        cg = node(f'curtain{k}', rt, (X0 + 2.0 + k * 6.0 - .8, Y0 + .16, 2.55))
        for q in range(4): box(f'curt{k}_{q}', (.12, .03, 1.5), (q * .1, (q % 2) * .03, -.75), mat('SH_Curt', 0xe8dca0, 0, .8, ntex='fabric_gray_nrm.jpg'), cg, rot=(0, 0, .3 if q % 2 else -.3))
        curts.append(cg)
    # classroom doors (sliding) with plates
    door_nodes = []
    for k in range(8):
        x0 = (X0 + 2.0 + (k // 2) * 6.0) if k % 2 == 0 else (X0 + 5.1 + (k // 2) * 6.0)
        dg = node(f'cdoor{k}', rt, (x0, Y1 - .12, 0))
        box(f'cd{k}_p', (1.0, .04, 2.15), (0, 0, 1.08), mat('SH_Door', 0x9a7a52, 0, .5, tex='wood_oak_col.jpg'), dg)
        box(f'cd{k}_win', (.5, .045, .6), (0, 0, 1.6), mat('SH_DoorGlass', 0xdcecf8, 0, .03, alpha=.3), dg)
        door_nodes.append((dg, x0))
        if k % 2 == 0:
            sign(f'plate{k // 2}', [f'2-{k // 2 + 1}'], .4, .16, (x0 + 1.5, Y1 - .11, 2.45), (30, 60, 120), (255, 255, 255), rt, rot=(0, 0, PI), res=(250, 100), emit=0)
    # lockers along classroom wall
    for seg in range(4):
        xs = X0 + 2.75 + seg * 6.0
        for q in range(4):
            box(f'lk{seg}{q}', (.4, .45, 1.2), (xs + .2 + q * .42, Y1 - .34, .6), mat(f'SH_Locker{q % 2}', (0x5a8ac8, 0x7aa0d0)[q % 2], .3, .4), rt)
            box(f'lk{seg}{q}_vent', (.25, .005, .06), (xs + .2 + q * .42, Y1 - .566, 1.05), M_blackmatte(), rt)
            cyl(f'lk{seg}{q}_knob', .015, .02, (xs + .35 + q * .42, Y1 - .57, .7), M_satin(), rt, 8, rot=(PI / 2, 0, 0))
    plane_uv('notice', 1.6, 1.0, (X0 + 12.6, Y1 - .111, 1.6), mat('SH_Notice', 0xffffff, 0, .7, tex=_tex('sh_notice.jpg', (800, 500), notice_fn('school'))), rt, rot=(0, 0, PI))
    rbox('fountain', (.5, .4, .9), (X1 - .6, Y0 + .4, .45), M_satin(), rt, .03)
    rbox('hydrant', (.6, .2, .8), (X1 - .4, Y1 - .3, 1.2), mat('SH_Hydrant', 0xd82a1a, .2, .4), rt, .02)
    sign('hydrant_t', ['소화전'], .4, .1, (X1 - .4, Y1 - .405, 1.45), (216, 42, 26), (255, 255, 255), rt, rot=(0, 0, PI), res=(200, 50), emit=0)
    tc = node('trophy_case', rt, (X0 + 1.0, Y1 - .4, 0))
    box('tc_body', (1.4, .45, 1.8), (0, 0, .9), M_walnut(), tc)
    box('tc_glass', (1.3, .02, 1.4), (0, -.235, 1.05), mat('SH_DoorGlass', 0xdcecf8, 0, .03, alpha=.3), tc)
    for q in range(6):
        lathe(f'trophy{q}', [(.04, 0), (.04, .02), (.01, .06), (.015, .12), (.06, .2), (.065, .24)], (-.45 + (q % 3) * .45, 0, .5 + (q // 3) * .55), mat('SH_Gold', 0xd8b048, .9, .3), tc, 16)
    sign('floor_sign', ['2층  ·  2학년'], 1.4, .25, (X1 - .11, 0, 2.6), (30, 60, 120), (255, 255, 255), rt, rot=(0, 0, -PI / 2), res=(700, 125), emit=.2)
    lights = node('lights', rt)
    fl = None
    for k in range(10):
        x = X0 + 1.5 + k * 2.3
        if k == 6:
            fl = node('flicker_tube', rt, (x, 0, H - .03)); box('tube_f', (1.2, .12, .04), (0, 0, 0), glow('SH_Tube', 0xf0f8ff, 14), fl)
        else: box(f'tube{k}', (1.2, .12, .04), (x, 0, H - .03), glow('SH_Tube', 0xf0f8ff, 14), lights)
    lights.scale = OFF; fl.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    pat = [1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1]
    clip(fl, 'flicker', 'scale', [(i * .2, (1, 1, 1) if v else OFF) for i, v in enumerate(pat)])
    dg, x0 = door_nodes[2]
    clip(dg, 'door', 'location', [(0, (x0, Y1 - .12, 0)), (.6, (x0, Y1 - .12, 0)), (1.6, (x0 - .95, Y1 - .07, 0)), (D_, (x0 - .95, Y1 - .07, 0))])
    for k, cg in enumerate(curts):
        clip(cg, 'curtain', 'rotation_euler', [(t, (-.06 * abs(math.sin(t * 1.3 + k)), 0, .03 * math.sin(t + k))) for t in [i / 8 for i in range(33)]])
    return rt

for f in (apt_lobby, school_hall): f.keep_origin = True
ASSETS = {'ka_set_apt_lobby': apt_lobby, 'ka_set_school_hall': school_hall}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
