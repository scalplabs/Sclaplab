"""Sets (HD upgrades of the old cutaway rooms ka_room_library / ka_room_reading_hall / ka_room_prison_cell):
ka_set_library: university library floor (about 16 x 11 m): rows of tall double-sided book stacks filled with books of mixed
  size and colour, end-panel call-number signs, long reading tables with green desk lamps and chairs, a quiet study zone with
  carrel booths, a loan desk with computers, a book return slot, a search kiosk, big windows and ceiling lights.
  Clips: 'illuminate', 'lamps' (desk lamps switch on one by one).
ka_set_prison: correctional facility (about 14 x 9 m): a cell-block corridor with two barred cells (bunk, toilet and sink,
  shelf, small high window), a guard post, and a visiting room with three booths split by glass, intercom phones and stools.
  Clips: 'illuminate', 'cell' (cell door slides open), 'flicker' (corridor light flickers).
All names fictional (KURO).  run: python3 a_set_library_prison.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, window_wall, plant
from a_set_platform_board import sign, glow, exec_chair, tile_tex

PI = math.pi
OFF = (.001, .001, .001)
BOOKC = [0x8a2a24, 0x24406a, 0x2a5a3a, 0x6a4a2a, 0xd8c8a0, 0x3a3a40, 0xa0622a, 0x5a2a5a, 0xc8a040, 0x2a6a7a, 0xe8e0d0, 0x7a1a1a]
def book_mats(): return [mat(f'LB_Book{c:06x}', c, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.3) for c in BOOKC] + [mat('LB_Pages', 0xf0e8d8, 0, .8)]

def books(mb, rnd, x0, x1, y, z, depth, face):
    x = x0
    while x < x1 - .02:
        t = rnd.uniform(.018, .05); h = rnd.uniform(.18, .3); d = rnd.uniform(.14, min(.24, depth))
        if x + t > x1: break
        ci = rnd.randrange(len(BOOKC))
        if rnd.random() < .06:                                   # a leaning book
            mb.box((t, d, h), (x + t / 2 + .02, y, z + h / 2 - .005), ci, ry=.25); x += t + .05; continue
        mb.box((t, d, h), (x + t / 2, y - face * (depth - d) / 2, z + h / 2), ci)
        if rnd.random() < .5: mb.box((t * .8, .002, h * .08), (x + t / 2, y - face * (depth / 2 - (depth - d)) - face * .001, z + h * .75), len(BOOKC))
        x += t + .002
        if rnd.random() < .03: x += rnd.uniform(.05, .15)        # gap

def stack(name, parent, loc, L, rnd, tiers=6, H=2.2, Dp=.6):
    g = node(name, parent, loc)
    fm = mat('LB_Stack', 0x6a6e72, .5, .4)
    mb = MB()
    mb.box((.03, L, H), (0, 0, H / 2), 0); mb.box((Dp, L, .1), (0, 0, .05), 0); mb.box((Dp, L, .03), (0, 0, H), 0)
    for s in (-1, 1): mb.box((Dp, .04, H), (0, s * L / 2, H / 2), 0)
    nb = int(L / .9)
    for k in range(1, nb): mb.box((Dp, .025, H - .1), (0, -L / 2 + k * L / nb, H / 2), 0)
    zs = [.1 + i * (H - .15) / tiers for i in range(tiers)]
    for z in zs: mb.box((Dp, L, .02), (0, 0, z), 0)
    mb.done(f'{name}_frame', [fm], g, uv=.5)
    bm = MB()
    import bmesh as _bm
    for side in (-1, 1):
        for z in zs:
            sub = MB(); books(sub, rnd, -L / 2 + .03, L / 2 - .03, 0, z + .01, Dp / 2 - .03, 1)
            M = Matrix.Translation((side * (Dp / 4), 0, 0)) @ Matrix.Rotation(-side * PI / 2, 4, 'Z')
            _bm.ops.transform(sub.bm, matrix=M, verts=sub.bm.verts)
            me = bpy.data.meshes.new('tmp'); sub.bm.to_mesh(me); sub.bm.free(); bm.bm.from_mesh(me); bpy.data.meshes.remove(me)
    bm.done(f'{name}_books', book_mats(), g, uv=.1)
    return g

def library(rt):
    rnd = random.Random(21)
    X0, X1, Y0, Y1, H = -8, 8, -5.5, 5.5, 3.4
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), mat('LB_Carpet', 0xffffff, 0, .9, tex='carpet_blue_col.jpg', ntex='carpet_blue_nrm.jpg', nstr=.5), rt), 1.5)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('LB_Ceil', 0xf0f0ec, 0, .9), rt)
    wm = mat('LB_Wall', 0xece6da, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.15)
    wall('w_right', (X1, Y0), (X1, Y1), rt, [(9.0, 10.4, 0, 2.3)], z1=H, m=wm, t=.15)
    wall('w_front', (X0, Y0), (X1, Y0), rt, z1=H, m=wm, t=.15)
    window_wall(rt, X0, X0 + .01, Y0, .6, H - .3, 1, 'dummy') if False else None
    wall('w_left_low', (X0, Y0), (X0, Y1), rt, z1=.6, m=wm, t=.15)
    for k in range(6):
        y0 = Y0 + .2 + k * 1.8
        box(f'win_glass{k}', (.03, 1.6, H - 1.0), (X0, y0 + .8, .6 + (H - 1.0) / 2), mat('LB_WinGlass', 0xe0ecf0, 0, .03, transm=.9, alpha=.2), rt)
        box(f'win_mull{k}', (.08, .08, H - .6), (X0, y0, .6 + (H - .6) / 2), mat('LB_Mull', 0x3a3a3e, .5, .4), rt)
    plane_uv('outside', 16, 6, (X0 - 6, 0, 2.5), mat('LB_Out', 0xffffff, 0, 1, tex='grass_col.jpg', emit_tex=True, emit=0xffffff, emit_s=.7), rt, rot=(0, 0, -PI / 2))
    # stacks on the right half
    for k in range(6):
        x = 1.2 + k * 1.15
        stack(f'stack{k}', rt, (x, 1.3, 0), 6.0, rnd)
        sign(f'stack{k}_sign', [f'{100 * (k + 3)}-{100 * (k + 3) + 99}', ['사회과학', '자연과학', '기술과학', '예술', '언어', '문학'][k]], .5, .32, (x, 1.3 - 3.03, 1.75), (30, 50, 90), (255, 255, 255), rt, res=(400, 260), emit=.4)
    # reading tables (left half) with green lamps
    lamps = []
    tm = M_walnut()
    for r_ in range(3):
        for c in range(2):
            tx, ty = -5.6 + c * 3.1, -2.8 + r_ * 2.5
            uv_box(rbox(f'rt{r_}{c}_top', (2.6, 1.1, .05), (tx, ty, .74), tm, rt, .01), 1.2)
            for s in (-1, 1): box(f'rt{r_}{c}_leg{s}', (.06, 1.0, .72), (tx + s * 1.2, ty, .36), tm, rt)
            for q in range(3):
                for sd in (-1, 1):
                    ch = node(f'rc{r_}{c}{q}{sd}', rt, (tx - .85 + q * .85, ty + sd * .8, 0), (0, 0, 0 if sd > 0 else PI))
                    cm = mat('LB_Chair', 0xffffff, 0, .4, tex='wood_pine_col.jpg')
                    rbox(f'rc{r_}{c}{q}{sd}_seat', (.44, .42, .04), (0, 0, .45), cm, ch, .01)
                    rbox(f'rc{r_}{c}{q}{sd}_back', (.42, .03, .4), (0, .2, .72), cm, ch, .01, rot=(-.1, 0, 0))
                    for lx in (-.19, .19):
                        for ly in (-.18, .18): box(f'rc{r_}{c}{q}{sd}_l{lx}{ly}', (.03, .03, .44), (lx, ly, .22), cm, ch)
                lp = node(f'lamp{r_}{c}{q}', rt, (tx - .85 + q * .85, ty, .765))
                cyl(f'lamp{r_}{c}{q}_base', .06, .02, (0, 0, 0), mat('LB_Brass', 0xc8a050, .9, .25), lp, 16)
                stick(f'lamp{r_}{c}{q}_stem', (0, 0, .02), (0, 0, .34), .008, mat('LB_Brass', 0xc8a050, .9, .25), lp, 8)
                cyl(f'lamp{r_}{c}{q}_shade', .06, .26, (-.13, 0, .34), mat('LB_GreenGlass', 0x1a6a3a, 0, .2, coat=.8), lp, 16, rot=(0, PI / 2, 0))
                bulb = box(f'lamp{r_}{c}{q}_glow', (.24, .08, .01), (0, 0, .3), glow('LB_LampGlow', 0xfff0c8, 6), lp)
                bulb.scale = OFF; lamps.append(bulb)
                if (q + r_) % 2 == 0:
                    ob = rbox(f'openbook{r_}{c}{q}', (.32, .22, .02), (tx - .85 + q * .85, ty - .3, .775), mat('LB_Pages', 0xf0e8d8, 0, .8), rt, .004)
    # carrels at the back wall
    for k in range(6):
        x = -7.2 + k * 1.0
        g = node(f'carrel{k}', rt, (x, Y1 - .45, 0))
        rbox(f'carrel{k}_desk', (.95, .6, .04), (0, 0, .74), tm, g, .01)
        for s in (-1, 1): box(f'carrel{k}_side{s}', (.03, .6, .55), (s * .47, 0, 1.0), tm, g)
        box(f'carrel{k}_front', (.95, .03, .55), (0, .29, 1.0), tm, g)
        box(f'carrel{k}_light', (.6, .04, .02), (0, .2, 1.25), glow('LB_CarrelLight', 0xfff4dc, 5), g)
    sign('quiet', ['정숙  QUIET ZONE'], 1.6, .3, (-4.7, Y1 - .085, 2.3), (240, 240, 230), (40, 40, 40), rt, rot=(0, 0, 0), res=(800, 150), emit=.2)
    # loan desk near the door (right wall, front)
    ld = node('loan_desk', rt, (6.2, -4.3, 0))
    rbox('ld_body', (3.0, .7, 1.0), (0, 0, .5), mat('LB_Desk', 0xf2f0ea, 0, .4), ld, .01)
    box('ld_top', (3.1, .8, .04), (0, 0, 1.02), tm, ld)
    for k in range(2):
        mn = node(f'ld_mon{k}', ld, (-.7 + k * 1.2, .15, 1.04))
        rbox(f'ld_mon{k}_s', (.5, .04, .32), (0, 0, .3), M_blackgloss(), mn, .008); stick(f'ld_mon{k}_p', (0, 0, 0), (0, 0, .15), .02, M_satin(), mn, 8)
        box(f'ld_mon{k}_scr', (.46, .005, .28), (0, -.023, .3), glow('LB_Screen', 0xd8e8ff, 1.5), mn)
    sign('ld_sign', ['대출 · 반납'], 1.4, .3, (6.2, -4.3, 2.4), (30, 50, 90), (255, 255, 255), rt, res=(700, 150), emit=.6)
    rbox('return_slot', (.6, .5, 1.1), (4.2, -4.9, .55), mat('LB_Return', 0x2a4a7a, 0, .4), rt, .01)
    sign('return_txt', ['도서 반납함'], .5, .15, (4.2, -4.9 + .26, .95), (42, 74, 122), (255, 255, 255), rt, rot=(0, 0, PI), res=(400, 120), emit=.3)
    ks = node('kiosk', rt, (4.2, -2.5, 0))
    rbox('kiosk_body', (.4, .4, 1.1), (0, 0, .55), M_satin(), ks, .01)
    box('kiosk_scr', (.34, .02, .26), (0, -.2, 1.0), glow('LB_Kiosk', 0xe8f0ff, 1.5), ks, rot=(.5, 0, 0))
    for k, (x, y) in enumerate(((-7.4, -5.0), (7.4, 4.9))): plant(f'plant{k}', rt, (x, y, 0), 1.6)
    lights = node('lights', rt)
    for i in range(5):
        for j in range(3): box(f'panel{i}{j}', (1.2, .6, .04), (-6 + i * 3, -3.5 + j * 3.5, H - .03), glow('LB_Panel', 0xfff8ec, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, b in enumerate(lamps):
        t0 = .3 + k * .15
        clip(b, 'lamps', 'scale', [(0, OFF), (t0, OFF), (t0 + .02, (1, 1, 1)), (4.0, (1, 1, 1))])
    return rt

def prison(rt):
    X0, X1, Y0, Y1, H = -7, 7, -4.5, 4.5, 3.0
    fl = mat('PR_Floor', 0xffffff, 0, .4, tex=_tex('pr_floor.jpg', (512, 512), tile_tex((150, 152, 148), (110, 112, 108), 4)), coat=.3)
    uv_box(box('floor', (X1 - X0, Y1 - Y0, .04), (0, 0, -.02), fl, rt), 1.6)
    box('ceiling', (X1 - X0, Y1 - Y0, .04), (0, 0, H + .02), mat('PR_Ceil', 0xc8cac6, 0, .9), rt)
    wm = mat('PR_Wall', 0xd8dcd4, 0, .8, tex='concrete_col.jpg')
    for nm, a, b in (('w_back', (X0, Y1), (X1, Y1)), ('w_left', (X0, Y0), (X0, Y1)), ('w_right', (X1, Y0), (X1, Y1)), ('w_front', (X0, Y0), (X1, Y0))):
        o = wall(nm, a, b, rt, z1=H, m=wm, t=.2)
    box('wainscot', (X1 - X0 - .1, .02, 1.1), (0, Y0 + .11, .55), mat('PR_Paint', 0x7a8a7a, 0, .6), rt)
    # cells along the back (y from 1.2 to Y1), corridor y -1..1.2, visiting room at x > 2 front
    cm = mat('PR_Bars', 0x6a6e72, .8, .35)
    cell_doors = []
    for k, cx in enumerate((-4.6, -1.4)):
        x0, x1 = cx - 1.5, cx + 1.5
        wall(f'cell{k}_side', (x1, 1.2), (x1, Y1), rt, z1=H, m=wm, t=.2)
        if k == 0: wall('cell_side0b', (x0, 1.2), (x0, Y1), rt, z1=H, m=wm, t=.2)
        mb = MB()
        for q in range(26):
            x = x0 + .1 + q * .11
            if x > cx + .3 and x < cx + 1.3: continue
            mb.cyl(.012, H - .1, (x, 1.2, .05), 0, 8)
        for z in (.05, 1.1, H - .08): mb.box((3.0, .05, .05), (cx, 1.2, z), 0)
        mb.done(f'cell{k}_bars', [cm], rt, uv=0)
        dr = node(f'cell{k}_door', rt, (cx + .8, 1.2, 0)); cell_doors.append(dr)
        dm = MB()
        for q in range(9): dm.cyl(.012, H - .2, (-.44 + q * .11, -.03, .08), 0, 8)
        for z in (.08, 1.0, H - .15): dm.box((1.0, .04, .05), (0, -.03, z), 0)
        dm.box((.12, .05, .2), (.4, -.06, 1.05), 1)
        dm.done(f'cell{k}_doorbars', [cm, mat('PR_Lock', 0x3a3a3e, .7, .4)], dr, uv=0)
        sign(f'cell{k}_num', [f'{301 + k}호'], .3, .14, (cx - 1.0, 1.15, 2.5), (240, 240, 236), (20, 20, 20), rt, rot=(0, 0, 0), res=(300, 140), emit=0)
        # bunk, toilet, sink, shelf, window
        bk = node(f'cell{k}_bunk', rt, (cx - .9, Y1 - 1.6, 0))
        rbox(f'cell{k}_bunkframe', (.9, 2.0, .08), (0, 0, .45), mat('PR_Steel', 0x8a8e92, .6, .4), bk, .01)
        rbox(f'cell{k}_mattress', (.85, 1.95, .12), (0, 0, .55), mat('PR_Mattress', 0x6a7a8a, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), bk, .04)
        rbox(f'cell{k}_blanket', (.86, 1.1, .03), (0, .3, .62), mat('PR_Blanket', 0x8a7a5a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), bk, .015)
        rbox(f'cell{k}_pillow', (.5, .3, .08), (0, -.75, .65), mat('PR_Pillow', 0xe8e8e2, 0, .8), bk, .03)
        for s in (-1, 1):
            for t in (-1, 1): box(f'cell{k}_bl{s}{t}', (.04, .04, .45), (s * .42, t * .95, .22), mat('PR_Steel', 0x8a8e92, .6, .4), bk)
        tl = node(f'cell{k}_toilet', rt, (cx + 1.0, Y1 - .45, 0))
        lathe(f'cell{k}_bowl', [(0, 0), (.16, 0), (.2, .25), (.22, .42), (.17, .42), (.15, .3), (0, .28)], (0, 0, 0), mat('PR_SteelBright', 0xc8ccd0, .9, .25), tl, 20)
        box(f'cell{k}_sink', (.4, .3, .15), (-.7, .1, .82), mat('PR_SteelBright', 0xc8ccd0, .9, .25), tl)
        box(f'cell{k}_shelf', (.8, .25, .03), (-.6, .2, 1.5), mat('PR_Steel', 0x8a8e92, .6, .4), tl)
        for q in range(3): box(f'cell{k}_book{q}', (.04, .18, .24), (-.85 + q * .06, .2, 1.63), mat(f'PR_Book{q}', [0x8a2a24, 0x24406a, 0xd8c8a0][q], 0, .6), tl)
        box(f'cell{k}_win', (.7, .1, .35), (cx, Y1 - .05, 2.4), glow('PR_Daylight', 0xe8f0ff, 3), rt)
        mb2 = MB()
        for q in range(5): mb2.cyl(.01, .35, (cx - .28 + q * .14, Y1 - .12, 2.22), 0, 6)
        mb2.done(f'cell{k}_winbars', [cm], rt, uv=0)
    # guard post at the corridor end
    gp = node('guard_post', rt, (-6.2, -2.6, 0))
    rbox('gp_desk', (1.2, .6, .9), (0, 0, .45), mat('PR_Desk', 0x5a6a5a, 0, .5), gp, .01)
    rbox('gp_mon', (.4, .04, .3), (0, .1, 1.1), M_blackgloss(), gp, .008)
    box('gp_scr', (.36, .005, .26), (0, .078, 1.1), glow('PR_CCTV', 0x9ab8a0, 1.2), gp)
    exec_chair('gp_chair', gp, (0, .7, 0), 0)
    # visiting room on the front-right: partition wall at x = 2, booths along y = -2.3 with glass
    wall('vis_wall', (1.5, Y0), (1.5, -1.2), rt, [(1.6, 2.6, 0, 2.2)], z1=H, m=wm, t=.2)
    vb = node('visit_booths', rt)
    for k in range(3):
        bx = 3.0 + k * 1.4
        box(f'vb{k}_counter', (1.3, .5, .8), (bx, -2.6, .4), mat('PR_Counter', 0x8a8e7a, 0, .5), vb)
        box(f'vb{k}_glass', (1.2, .03, 1.1), (bx, -2.6, 1.35), mat('PR_Glass', 0xe0ecf0, 0, .03, transm=.9, alpha=.2), vb)
        for s in (-1, 1):
            box(f'vb{k}_div{s}', (.05, 1.6, 1.9), (bx + s * .675, -2.6, .95), mat('PR_Div', 0xb8bcb0, 0, .6), vb)
            ph = node(f'vb{k}_phone{s}', vb, (bx + .45, -2.6 + s * .2, .82))
            rbox(f'vb{k}_ph{s}_base', (.1, .08, .2), (0, s * .02, .1), M_blackmatte(), ph, .01)
            rbox(f'vb{k}_ph{s}_hs', (.05, .05, .2), (0, s * .045, .12), M_blackgloss(), ph, .015)
            cyl(f'vb{k}_stool{s}', .18, .45, (bx, -2.6 + s * .7, 0), mat('PR_Stool', 0x5a6a7a, .4, .4), vb, 18)
    sign('vis_sign', ['접견실'], .8, .25, (1.5 + .12, -2.0, 2.5), (40, 60, 50), (255, 255, 255), rt, rot=(0, 0, PI / 2), res=(400, 125), emit=.4)
    lights = node('lights', rt)
    for k in range(4): box(f'cor{k}', (1.2, .25, .05), (-5 + k * 2.2, .1, H - .03), glow('PR_Tube', 0xf0f6ff, 6), lights)
    for k in range(2): box(f'vis{k}', (1.2, .25, .05), (3.5 + k * 2.0, -2.0, H - .03), glow('PR_Tube', 0xf0f6ff, 6), lights)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.4, OFF), (.45, (1, 1, 1)), (D_, (1, 1, 1))])
    fk = bpy.data.objects['cor2']
    clip(fk, 'flicker', 'scale', [(0, (1, 1, 1)), (.3, OFF), (.35, (1, 1, 1)), (.9, (1, 1, 1)), (.95, OFF), (1.05, (1, 1, 1)), (1.1, OFF), (1.4, (1, 1, 1)), (2.0, (1, 1, 1))])
    for dr in cell_doors:
        x0 = dr.location.x
        clip(dr, 'cell', 'location', [(0, (x0, 1.2, 0)), (.5, (x0, 1.2, 0)), (2.0, (x0 - 1.0, 1.2, 0)), (3.5, (x0 - 1.0, 1.2, 0))])
    return rt

from mathutils import Matrix
for f in (library, prison): f.keep_origin = True
ASSETS = {'ka_set_library': library, 'ka_set_prison': prison}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
