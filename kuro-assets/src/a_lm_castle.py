"""Landmark 10: 'KURO CASTLE', a fairytale castle (original design; real scale: island r 46 m in a moat, curtain walls
52 x 54 m with ten round towers, keep 26 x 24 m, great tower with spire to ~62 m above the water).
Outside: grassy island ringed by a moat, drawbridge, gatehouse with portcullis, white crenellated walls and towers with
blue conical roofs, gold finials and pennants, cobbled courtyard with a well, trees and torch posts, keep with a gabled
slate roof, corner turrets, a rose window over the doors and stained-glass windows down both sides.
Inside: the great hall: rib-vaulted midnight-blue ceiling with gold stars, arcades of columns, stained-glass windows,
long banquet table with high-backed chairs, candelabra and tableware, four candle chandeliers, a walk-in fireplace,
suits of armour, wall torches, heraldic banners, minstrels' gallery over the doors, and the throne on a dais.
Clips: 'illuminate' (windows, torches, lanterns), 'lower' (drawbridge), 'raise' (portcullis), 'open' (hall doors),
'wave' (pennants), 'sway' (chandeliers, banners), 'flicker' (torches, candles), 'burn' (fireplace),
'flythrough' (28 s: over the moat -> drawbridge comes down and the portcullis goes up -> through the gate -> across the
courtyard -> hall doors open -> down the banquet table to the throne -> tilt up to the chandeliers and the vault).
Props also exported alone: ka_suit_of_armor, ka_banquet_table, ka_castle_fireplace ('burn'), ka_wall_torch ('flicker'),
ka_portcullis ('raise'), ka_drawbridge ('lower'), ka_tower_pennant ('wave').
run: python3 a_lm_castle.py [name ...]"""
from lm_common import *
import bmesh
from a_lm_cathedral import candle_corona, stained_glass_window, rose_window, candle
from a_museum import hanging_banner
from a_nature2 import summer_tree
from a_water import M_water

U = math.pi / 2
G = 2.0                     # island / ground level above the moat bed
WST = lambda: mat('CsStone', 0xd3c8b2, 0, .8)
WST2 = lambda: mat('CsStoneTrim', 0xafa189, 0, .85)
ROOF = lambda: mat('CsRoofBlue', 0x2f5596, .1, .45)
GILT = lambda: mat('CsGilt', 0xdcb24c, 1, .25)
IRON = lambda: mat('CsIron', 0x26272b, .8, .5)
WOOD = lambda: mat('CsOak', 0x5a3a22, 0, .6)
WOODL = lambda: mat('CsOakLight', 0x8a6238, 0, .6)
FLOOR = lambda: mat('CsFloor', 0x8b8274, 0, .7)
COBB = lambda: mat('CsCobble', 0x9a9284, 0, .9)
GRASS = lambda: mat('CsGrass', 0x5a9a42, 0, .9)
RED = lambda: mat('CsVelvetRed', 0x8e1c26, 0, .8)
VAULT = lambda: mat('CsVaultBlue', 0x1c2a58, 0, .7)
STEEL = lambda: mat('CsArmor', 0xb9bec6, 1, .28)
WINLIT = lambda: M_glow('CsWindowLit', 0xffc878, 3.2)
FIRE = lambda: M_glow('CsTorchFire', 0xff9a30, 7)

# ------------------------------------------------------------------ building blocks
def cone_roof(name, parent, x, y, z, r, h, flare=.7):
    prof = [(r + flare, 0), (r + flare * .55, .35), (r * .85, h * .25), (r * .45, h * .62), (.12, h * .97), (0, h)]
    lathe(name, prof, (x, y, z), ROOF(), parent, 40)
    for k in range(5):
        torus(f'{name}_band{k}', r * (1 - .18 * k) + flare * .3, .03, (x, y, z + h * .12 * k + .4), mat('CsRoofBand', 0x24467e, .1, .5), parent, 40, 4)
    lathe(f'{name}_finial', [(0, 0), (.14, .1), (.06, .5), (.18, .75), (.04, 1.0), (.03, 2.0), (0, 2.1)], (x, y, z + h - .05), GILT(), parent, 12)
    return z + h + 2.0

def pennant(name, parent, loc, col=0xc4202e, L=2.4):
    """flag on a short pole top; 'wave' bends the cloth in two segments"""
    p = node(name, parent, loc)
    stick(f'{name}_pole', (0, 0, 0), (0, 0, 1.6), .04, GILT(), p, 6)
    a = node(f'{name}_seg0', p, (0, 0, 1.55)); b = node(f'{name}_seg1', a, (L / 2, 0, 0))
    fab = mat(f'CsPennant{col:06x}', col, 0, .7, double=True)
    mesh_obj(f'{name}_c0', [(0, 0, 0), (L / 2, 0, -.05), (L / 2, 0, -.55), (0, 0, -.7)], [(0, 1, 2, 3)], fab, a)
    mesh_obj(f'{name}_c1', [(0, 0, -.05), (L / 2, 0, -.3), (0, 0, -.55)], [(0, 1, 2)], fab, b)
    clip(a, 'wave', 'rotation_euler', cyck(1.6, [(0, 0, .15), (0, 0, -.1)]))
    clip(b, 'wave', 'rotation_euler', cyck(1.6, [(0, 0, -.3), (0, 0, .25)]))
    return p

def merlons(name, parent, p0, p1, z, thick, out_side, obs, step=1.7, w=1.0, h=1.2):
    """crenellation along a wall top from p0 to p1 (2D); out_side shifts the parapet to one face"""
    a = Vector((p0[0], p0[1], 0)); b = Vector((p1[0], p1[1], 0)); d = b - a; L = d.length; rz = math.atan2(d.y, d.x)
    nrm = Vector((-d.y, d.x, 0)).normalized() * out_side
    n = max(1, int(L / step))
    obs.append(box(f'{name}_parapet', (L, .5, .5), tuple((a + b) / 2 + nrm * (thick / 2 - .25) + Vector((0, 0, z + .25))), WST(), parent, rot=(0, 0, rz)))
    for i in range(n):
        c = a + d * ((i + .5) / n) + nrm * (thick / 2 - .25)
        obs.append(box(f'{name}_m{i}', (w, .5, h), (c.x, c.y, z + .5 + h / 2), WST(), parent, rot=(0, 0, rz), bev=.03))

def round_tower(name, parent, x, y, r, h, roof_h, col=0xc4202e, slits=True):
    t = node(name, parent, (x, y, 0))
    cyl(f'{name}_body', r, h, (0, 0, 0), WST(), t, 40)
    lathe(f'{name}_batter', [(r + .7, 0), (r + .7, .2), (r, 2.6), (0, 2.6)], (0, 0, 0), WST2(), t, 40)
    torus(f'{name}_string', r + .05, .12, (0, 0, h * .55), WST2(), t, 40, 6)
    lathe(f'{name}_corbel', [(r, h - 1.6), (r + .55, h - .4), (r + .55, h + .2), (0, h + .2)], (0, 0, 0), WST2(), t, 40)
    for k in range(20):
        a = k * 2 * math.pi / 20
        box(f'{name}_corb{k}', (.35, .5, .9), ((r + .3) * math.cos(a), (r + .3) * math.sin(a), h - 1.0), WST2(), t, rot=(0, 0, a + U), bev=.04)
    if slits:
        g = glow_on(node(f'{name}_win', t), .4 + random.random() * 1.5)
        for k in range(4):
            a = k * U + U / 2 + random.uniform(-.2, .2)
            for zz in (h * .35, h * .7):
                box(f'{name}_slit{k}{zz:.0f}', (.38, .2, 1.3), ((r - .05) * math.cos(a), (r - .05) * math.sin(a), zz), WINLIT(), g, rot=(0, 0, a + U))
                box(f'{name}_slit_hood{k}{zz:.0f}', (.6, .25, .14), ((r + .05) * math.cos(a), (r + .05) * math.sin(a), zz + .72), WST2(), t, rot=(0, 0, a + U))
    top = cone_roof(f'{name}_roof', t, 0, 0, h + .2, r, roof_h)
    pennant(f'{name}_flag', t, (0, 0, top - .4), col)
    return t

# ------------------------------------------------------------------ props
def wall_torch(rt, t0=.8):
    """iron wall bracket with a burning torch (origin on the wall, faces -y)"""
    box('wt_plate', (.18, .04, .3), (0, 0, 0), IRON(), rt)
    stick('wt_arm', (0, -.02, -.05), (0, -.3, .1), .02, IRON(), rt, 6)
    lathe('wt_cup', [(0, 0), (.05, 0), (.09, .14), (.08, .15), (0, .12)], (0, -.32, .08), IRON(), rt, 12)
    cyl('wt_stick', .035, .35, (0, -.32, -.2), WOOD(), rt, 8)
    f = node('wt_flame', rt, (0, -.32, .22))
    g = glow_on(node('wt_glow', f), t0)
    cyl('wt_fire', .09, .32, (0, 0, 0), FIRE(), g, 10, r2=0)
    sphere('wt_fire_core', .07, (0, 0, .05), M_glow('CsTorchCore', 0xffe08a, 9), g, 8, 6)
    clip(f, 'flicker', 'scale', cyck(.6 + t0 * .1, [(1, 1, 1), (.85, .85, 1.25), (1.1, 1.1, .85), (.95, .95, 1.1)]))

def wall_torch_prop(rt):
    wall_torch(rt); finish(2.0)
wall_torch_prop.keep_origin = True

def suit_of_armor(rt):
    """plate armour on a stone plinth holding a halberd (faces -y)"""
    box('sa_plinth', (.9, .7, .3), (0, 0, .15), WST2(), rt, bev=.03)
    z0 = .3
    for s in (-1, 1):
        box(f'sa_foot{s}', (.16, .32, .08), (s * .13, -.06, z0 + .04), STEEL(), rt, bev=.03)
        cyl(f'sa_greave{s}', .075, .42, (s * .13, 0, z0 + .08), STEEL(), rt, 12, r2=.065)
        sphere(f'sa_knee{s}', .08, (s * .13, -.02, z0 + .52), STEEL(), rt, 10, 8)
        cyl(f'sa_cuisse{s}', .085, .4, (s * .12, 0, z0 + .56), STEEL(), rt, 12, r2=.1)
    lathe('sa_tasset', [(.0, z0 + .92), (.22, z0 + .92), (.2, z0 + 1.08), (0, z0 + 1.08)], (0, 0, 0), STEEL(), rt, 20).scale = (1, .75, 1)
    lathe('sa_cuirass', [(0, z0 + 1.05), (.19, z0 + 1.07), (.22, z0 + 1.3), (.24, z0 + 1.5), (.2, z0 + 1.6), (0, z0 + 1.62)], (0, 0, 0), STEEL(), rt, 24).scale = (1, .72, 1)
    cyl('sa_gorget', .1, .1, (0, 0, z0 + 1.6), STEEL(), rt, 16)
    for s in (-1, 1):
        sphere(f'sa_pauldron{s}', .13, (s * .27, 0, z0 + 1.52), STEEL(), rt, 12, 8, (1.1, 1, .8))
        cyl(f'sa_arm{s}', .06, .55, (s * .3, 0, z0 + .95), STEEL(), rt, 10)
        sphere(f'sa_elbow{s}', .07, (s * .3, 0, z0 + 1.22), STEEL(), rt, 10, 8)
        box(f'sa_gauntlet{s}', (.1, .12, .14), (s * .3, -.02, z0 + .9), STEEL(), rt, bev=.03)
    lathe('sa_helm', [(0, 0), (.12, .02), (.13, .14), (.1, .26), (0, .3)], (0, 0, z0 + 1.68), STEEL(), rt, 20)
    box('sa_visor', (.2, .05, .1), (0, -.12, z0 + 1.84), STEEL(), rt, bev=.02)
    for k in range(3): box(f'sa_slit{k}', (.16, .055, .012), (0, -.125, z0 + 1.81 + k * .03), mat('CsSlitDark', 0x0a0a0c, 0, .9), rt)
    sphere('sa_plume', .09, (0, .05, z0 + 2.02), RED(), rt, 10, 8, (.5, 1.4, 1.2))
    stick('sa_halberd', (.3, -.05, z0 + .2), (.3, -.05, z0 + 2.5), .02, WOOD(), rt, 6)
    mesh_obj('sa_blade', [(.3, -.05, z0 + 2.2), (.55, -.05, z0 + 2.25), (.55, -.05, z0 + 2.45), (.3, -.05, z0 + 2.4)], [(0, 1, 2, 3)], STEEL(), rt)
    mesh_obj('sa_spike', [(.28, -.05, z0 + 2.48), (.32, -.05, z0 + 2.48), (.3, -.05, z0 + 2.85)], [(0, 1, 2)], STEEL(), rt)
    rest(0)
suit_of_armor.keep_origin = True

def hi_chair(name, parent, loc, rz):
    c = node(name, parent, loc, (0, 0, rz))
    box(f'{name}_seat', (.55, .5, .08), (0, 0, .48), WOOD(), c, bev=.02)
    box(f'{name}_cush', (.5, .45, .05), (0, 0, .54), RED(), c, bev=.02)
    box(f'{name}_back', (.55, .07, 1.0), (0, .23, 1.0), WOOD(), c, bev=.02)
    box(f'{name}_back_panel', (.4, .02, .6), (0, .19, 1.05), RED(), c)
    lathe(f'{name}_crest', [(0, 0), (.12, 0), (.05, .12), (0, .14)], (0, .23, 1.5), GILT(), c, 10)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'{name}_leg{sx}{sy}', (.06, .06, .48), (sx * .23, sy * .2, .24), WOOD(), c)
    return c

def banquet_table(rt, L=12.0, chairs=True, seed=3):
    """long oak table along y with runner, tableware, candelabra and high-backed chairs (origin floor centre)"""
    rnd = random.Random(seed)
    box('bt_top', (1.7, L, .1), (0, 0, .82), WOOD(), rt, bev=.02)
    box('bt_apron', (1.5, L - .3, .14), (0, 0, .7), WOOD(), rt)
    box('bt_runner', (.6, L - .6, .006), (0, 0, .873), RED(), rt)
    for k in range(int(L / 2) + 1):
        y = -L / 2 + .4 + k * (L - .8) / int(L / 2)
        for sx in (-1, 1): lathe(f'bt_leg{k}{sx}', [(.09, 0), (.06, .1), (.1, .35), (.06, .6), (.08, .66), (0, .66)], (sx * .6, y, 0), WOOD(), rt, 12)
    n = int(L / 1.2)
    for i in range(n):
        y = -L / 2 + .6 + i * (L - 1.2) / (n - 1)
        for sx in (-1, 1):
            cyl(f'bt_plate{i}{sx}', .16, .015, (sx * .55, y, .874), mat('CsPewter', 0xa8a8a2, .8, .35), rt, 20)
            lathe(f'bt_goblet{i}{sx}', [(.05, 0), (.012, .02), (.01, .1), (.045, .13), (.05, .2), (.045, .2), (0, .13)], (sx * .45, y + .22, .874), GILT(), rt, 12)
            if chairs: hi_chair(f'bt_chair{i}{sx}', rt, (sx * 1.25, y, 0), -sx * U)
    for k in range(4):
        y = -L / 2 + L * (k + .5) / 4
        cb = node(f'bt_candelabra{k}', rt, (0, y, .874))
        lathe(f'bt_cb_stem{k}', [(.12, 0), (.04, .05), (.03, .4), (.05, .45), (0, .45)], (0, 0, 0), GILT(), cb, 12)
        for j, (dx, dz) in enumerate(((-.25, .5), (0, .62), (.25, .5))):
            stick(f'bt_cb_arm{k}{j}', (0, 0, .42), (dx, 0, dz - .05), .012, GILT(), cb, 6)
            cyl(f'bt_cb_cup{k}{j}', .035, .04, (dx, 0, dz - .06), GILT(), cb, 10)
            candle(f'bt_cb_c{k}{j}', cb, (dx, 0, dz - .02), .18, .018, k * 3 + j)
    for k in range(3):
        y = -L / 2 + L * (k + 1) / 4
        lathe(f'bt_platter{k}', [(0, 0), (.32, .0), (.35, .04), (0, .02)], (0, y, .874), mat('CsSilver', 0xd8d8d4, 1, .2), rt, 24)
        sphere(f'bt_roast{k}', .16, (0, y, .96), mat('CsRoast', 0x8a4a22, 0, .5, coat=.3), rt, 14, 10, (1.4, 1, .8))
        for j in range(5): sphere(f'bt_fruit{k}{j}', .045, (rnd.uniform(-.2, .2), y + rnd.uniform(.3, .6), .92), mat('CsApple', (0xb8242a, 0x8aa83a, 0xe0b83a)[j % 3], 0, .4), rt, 8, 6)
        sphere(f'bt_bread{k}', .09, (.2, y - .5, .93), mat('CsBread', 0xc08a4a, 0, .7), rt, 10, 8, (1.5, 1, .7))
    rest(0)
banquet_table.keep_origin = True

def castle_fireplace(rt):
    """walk-in stone fireplace with hood, andirons and burning logs (origin floor centre, opening faces -y)"""
    box('cf_back', (4.2, .4, 4.0), (0, .6, 2.0), WST2(), rt)
    for s in (-1, 1):
        box(f'cf_jamb{s}', (.7, 1.2, 2.6), (s * 1.75, 0, 1.3), WST(), rt, bev=.04)
        lathe(f'cf_col{s}', [(.18, 0), (.14, .2), (.14, 2.3), (.22, 2.45), (.22, 2.6), (0, 2.6)], (s * 1.75, -.62, 0), WST2(), rt, 16)
    box('cf_inside', (2.8, .9, 2.4), (0, .1, 1.2), mat('CsSoot', 0x151210, 0, .95), rt)
    box('cf_lintel', (4.4, 1.3, .6), (0, -.05, 2.9), WST(), rt, bev=.04)
    box('cf_frieze', (4.0, .05, .3), (0, -.72, 2.9), GILT(), rt)
    verts = [(-2.2, -.7, 3.2), (2.2, -.7, 3.2), (1.0, .4, 6.5), (-1.0, .4, 6.5), (-2.2, .8, 3.2), (2.2, .8, 3.2), (1.0, .8, 6.5), (-1.0, .8, 6.5)]
    from a_lm_operahouse import solid
    solid('cf_hood', verts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)], WST(), rt)
    cyl('cf_shield', .5, .08, (0, -.18, 4.6), RED(), rt, 3, rot=(U, 0, math.pi), r2=.5)
    box('cf_hearth', (4.8, 1.6, .12), (0, -.6, .06), WST2(), rt)
    for s in (-1, 1):
        stick(f'cf_andiron{s}', (s * .6, -.3, .12), (s * .6, .4, .12), .04, IRON(), rt, 6)
        stick(f'cf_andiron_up{s}', (s * .6, -.3, .12), (s * .6, -.3, .55), .05, IRON(), rt, 6)
        sphere(f'cf_andiron_k{s}', .07, (s * .6, -.3, .58), GILT(), rt, 8, 6)
    for k in range(4): cyl(f'cf_log{k}', .12, 1.4, (-.7, -.05 + k * .12, .25 + (k == 3) * .18), mat('CsLog', 0x4a3020, 0, .9), rt, 10, rot=(0, U, .15 - k * .1))
    for k in range(7):
        f = node(f'cf_flame{k}', rt, (-.6 + k * .2, .05, .3))
        cyl(f'cf_flame_c{k}', .14 + .04 * (k % 2), .7 + .25 * (k % 3), (0, 0, 0), M_glow('CsFire', (0xff7a1a, 0xffb43a, 0xffd060)[k % 3], 7), f, 10, r2=0)
        clip(f, 'burn', 'scale', cyck(.5 + k * .06, [(1, 1, 1), (.8, .8, 1.3), (1.1, 1.1, .8)]))
    rest(0)
castle_fireplace.keep_origin = True

def portcullis(rt, W=5.6, H=7.0):
    """iron-shod oak grid in the gate (origin bottom centre); 'raise' lifts it 6.6 m"""
    pc = node('pc_grid', rt)
    obs = []
    nx = 9
    for i in range(nx):
        x = -W / 2 + .2 + i * (W - .4) / (nx - 1)
        obs.append(box(f'pc_v{i}', (.16, .16, H), (x, 0, H / 2), WOOD(), pc))
        mesh_obj(f'pc_tip{i}', [(x - .08, 0, 0), (x + .08, 0, 0), (x, 0, -.35)], [(0, 1, 2)], IRON(), pc)
    for j in range(7):
        obs.append(box(f'pc_h{j}', (W, .18, .16), (0, -.02, .6 + j * (H - 1) / 6), WOOD(), pc))
    join('pc_bars', obs, pc)
    for i in range(nx):
        for j in range(7):
            x = -W / 2 + .2 + i * (W - .4) / (nx - 1)
            if (i + j) % 2 == 0: sphere(f'pc_rivet{i}{j}', .05, (x, -.12, .6 + j * (H - 1) / 6), IRON(), pc, 6, 4)
    clip(pc, 'raise', 'location', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (3.0, (0, 0, 6.6))])
    return pc

def portcullis_prop(rt):
    portcullis(rt); rest(0)
portcullis_prop.keep_origin = True

def drawbridge(rt, L=9.0, W=5.6):
    """plank bridge hinged at the origin, extends toward -y when lowered; 'lower' brings it down from upright"""
    hn = node('db_hinge', rt)
    obs = []
    for i in range(14):
        obs.append(box(f'db_plank{i}', (W / 14 - .02, L, .22), (-W / 2 + (i + .5) * W / 14, -L / 2, -.11), WOODL(), hn))
    for y in (.6, L / 2, L - .6):
        obs.append(box(f'db_band{y}', (W + .1, .25, .06), (0, -y, .02), IRON(), hn))
    join('db_deck', obs, hn)
    for s in (-1, 1):
        box(f'db_beam{s}', (.3, L, .35), (s * (W / 2 + .1), -L / 2, -.05), WOOD(), hn)
        torus(f'db_ring{s}', .18, .04, (s * (W / 2 - .2), -L + .3, .1), IRON(), hn, 12, 4, rot=(0, U, 0))
    clip(hn, 'lower', 'rotation_euler', [(0, (-U, 0, 0)), (.5, (-U, 0, 0)), (4.0, (0, 0, 0))])
    return hn

def drawbridge_prop(rt):
    drawbridge(rt); rest(4.0)
drawbridge_prop.keep_origin = True

def tower_pennant(rt):
    pennant('tp', rt, (0, 0, 0)); rest(0)
tower_pennant.keep_origin = True

# ------------------------------------------------------------------ the castle
def castle(rt):
    random.seed(10)
    rnd = random.Random(10)
    # ---------------- landform: island, moat, outer ground
    lathe('cs_outer_ground', [(54, G), (160, G)], (0, 0, 0), GRASS(), rt, 96, close_top=False, close_bot=False)
    lathe('cs_moat_bed', [(45.6, G), (46.2, G - .4), (47.2, .5), (52.8, .5), (53.8, G - .4), (54.4, G)], (0, 0, 0), mat('CsMoatBank', 0x6b6a52, 0, .95), rt, 96, close_top=False, close_bot=False)
    lathe('cs_moat_water', [(46.0, 1.35), (54.0, 1.35)], (0, 0, 0), M_water(), rt, 96, close_top=False, close_bot=False)
    cyl('cs_island', 46.0, G, (0, 0, 0), GRASS(), rt, 96)
    for k in range(40):
        a = rnd.uniform(0, 6.3); d = rnd.choice((rnd.uniform(46.2, 47.0), rnd.uniform(53.0, 53.8)))
        sphere(f'cs_bank_rock{k}', rnd.uniform(.3, .7), (d * math.cos(a), d * math.sin(a), 1.4), mat('CsRock', 0x8a857a, 0, .9), rt, 8, 6, (1.4, 1, .6))
    for k in range(18):
        a = rnd.uniform(0, 6.3); d = rnd.uniform(47.0, 53.0)
        if abs(math.atan2(math.sin(a), math.cos(a)) + U) < .2: continue
        cyl(f'cs_lily{k}', rnd.uniform(.25, .45), .02, (d * math.cos(a), d * math.sin(a), 1.36), mat('CsLilyPad', 0x3f7a2e, 0, .5), rt, 12)
    S = node('cs_site', rt, (0, 0, G))
    # ---------------- curtain walls, towers, gatehouse
    X, Y0, Y1, WH, WT = 26.0, -24.0, 30.0, 10.0, 2.6
    obs = []
    for nm, p0, p1, out in (('back', (-X, Y1), (X, Y1), 1), ('left', (-X, Y0), (-X, Y1), 1), ('right', (X, Y1), (X, Y0), 1),
                            ('frontl', (-X, Y0), (-3.3, Y0), -1), ('frontr', (3.3, Y0), (X, Y0), -1)):
        a = Vector(p0); b = Vector(p1); d = b - a; L = d.length; c = (a + b) / 2; rz = math.atan2(d.y, d.x)
        obs.append(box(f'cs_wall_{nm}', (L, WT, WH), (c.x, c.y, WH / 2), WST(), S, rot=(0, 0, rz)))
        obs.append(box(f'cs_wall_{nm}_base', (L, WT + .8, 1.2), (c.x, c.y, .6), WST2(), S, rot=(0, 0, rz)))
        obs.append(box(f'cs_wall_{nm}_string', (L, WT + .2, .25), (c.x, c.y, WH - .6), WST2(), S, rot=(0, 0, rz)))
        merlons(f'cs_mer_{nm}', S, p0, p1, WH, WT, out, obs)
    obs.append(box('cs_gate_lintel', (6.6, WT, WH - 7.2), (0, Y0, 7.2 + (WH - 7.2) / 2), WST(), S))
    merlons('cs_mer_gate', S, (-3.3, Y0), (3.3, Y0), WH, WT, -1, obs)
    join('cs_walls', obs, S)
    gate_arch = node('cs_gate_arch', S, (0, Y0 - WT / 2 - .02, 0), (U, 0, 0))
    torus('cs_gate_arch_ring', 2.95, .25, (0, 5.6, 0), WST2(), gate_arch, 32, 6, arc=math.pi)
    for k, (x, y, r, h, rh) in enumerate(((-X, Y0, 4.6, 16, 10), (X, Y0, 4.6, 16, 10), (-X, Y1, 4.6, 16, 10), (X, Y1, 4.6, 16, 10),
                                          (-X, 3.0, 3.6, 13.5, 8), (X, 3.0, 3.6, 13.5, 8), (-6.0, Y0 - .4, 3.8, 15.5, 9), (6.0, Y0 - .4, 3.8, 15.5, 9))):
        round_tower(f'cs_tower{k}', S, x, y, r, h, rh, (0xc4202e, 0x2a4ed8, 0xe6a826)[k % 3])
    # gate passage: floor, side walls, portcullis, doors
    box('cs_gate_floor', (5.8, WT + 6, .06), (0, Y0 + 1.0, .0), COBB(), S)
    pcn = node('cs_portcullis', S, (0, Y0 - WT / 2 + .35, 0))
    pc = portcullis(pcn, 5.6, 7.0)
    for s in (-1, 1):
        box(f'cs_gate_jamb{s}', (.4, WT + .1, 7.2), (s * 3.0, Y0, 3.6), WST2(), S)
    # drawbridge over the moat (hinged at the island edge)
    path = node('cs_bridge_path', S)
    box('cs_approach', (6.0, 46.0 + Y0 - .5 + 1.5, .05), (0, (Y0 - 46.0) / 2 - .5, .0), COBB(), path)
    dbn = node('cs_drawbridge', rt, (0, -45.9, G + .05))
    db = drawbridge(dbn, 8.8, 5.6)
    for s in (-1, 1):
        for y in (-46.0, -54.4):
            cyl(f'cs_bridge_pier{s}{y}', .35, 2.2, (s * 3.2, y, G - 2.0), WST2(), rt, 12)
        cyl(f'cs_bridge_post{s}', .25, 4.4, (s * 3.2, -45.6, G), WST2(), rt, 12)
    # ---------------- courtyard
    box('cs_court', (2 * X - WT, Y1 - Y0 - WT, .04), (0, (Y0 + Y1) / 2, -.01), COBB(), S)
    obs = []
    for k in range(-12, 13):
        obs.append(box(f'cs_court_jx{k}', (.05, Y1 - Y0 - WT - .2, .006), (k * 2.0, (Y0 + Y1) / 2, .012), mat('CsCobbleJoint', 0x6e675c, 0, .95), S))
    join('cs_court_joints', obs, S)
    wl = node('cs_well', S, (-11, -12, 0))
    annulus('cs_well_wall', wl, .9, 1.25, 0, .9, WST2(), 32)
    cyl('cs_well_water', .9, .05, (0, 0, .3), M_water(), wl, 24)
    for s in (-1, 1): box(f'cs_well_post{s}', (.18, .18, 2.4), (s * 1.05, 0, 1.2), WOOD(), wl)
    stick('cs_well_axle', (-1.1, 0, 2.0), (1.1, 0, 2.0), .06, WOOD(), wl, 8)
    for s in (-1, 1):
        mesh_obj(f'cs_well_roof{s}', [(-1.5, 0, 2.95), (1.5, 0, 2.95), (1.5, s * 1.1, 2.3), (-1.5, s * 1.1, 2.3)], [(0, 1, 2, 3)], ROOF(), wl)
    stick('cs_well_rope', (0, 0, 2.0), (0, 0, 1.0), .015, mat('CsRope', 0xb09a6a, 0, .9), wl, 4)
    lathe('cs_well_bucket', [(0, 0), (.15, 0), (.18, .25), (0, .25)], (0, 0, .8), WOOD(), wl, 12)
    for k, (x, y) in enumerate(((-18, -14), (18, -14), (18, 0))):
        place(summer_tree, S, f'cs_tree{k}', (x, y, 0), rnd.uniform(0, 6), .9)
    for k, (x, y) in enumerate(((-4, -16), (4, -16), (-4, -8), (4, -8))):
        tp = node(f'cs_torchpost{k}', S, (x, y, 0))
        cyl(f'cs_tp_post{k}', .1, 2.4, (0, 0, 0), IRON(), tp, 8)
        lathe(f'cs_tp_cage{k}', [(.05, 0), (.25, .3), (.25, .5), (0, .55)], (0, 0, 2.4), IRON(), tp, 8)
        fl = node(f'cs_tp_flick{k}', tp, (0, 0, 2.7)); g = glow_on(node(f'cs_tp_fire{k}', fl), .6 + .1 * k)
        cyl(f'cs_tp_flame{k}', .18, .55, (0, 0, -.1), FIRE(), g, 10, r2=0)
        clip(fl, 'flicker', 'scale', cyck(.7, [(1, 1, 1), (.85, .85, 1.25), (1.1, 1.1, .85)]))
    box('cs_court_path', (5.0, 22, .02), (0, -13.0, .045), WST2(), S)
    # ---------------- keep
    KX, KY0, KY1, KH, KT = 13.0, -2.0, 22.0, 18.0, 1.2
    IX, IY0, IY1 = KX - KT, KY0 + KT, KY1 - KT     # inner faces
    box('cs_keep_floor', (2 * IX, IY1 - IY0, .06), (0, (IY0 + IY1) / 2, -.01), FLOOR(), S)   # top at +.02
    obs = []
    for k in range(-11, 12): obs.append(box(f'cs_fl_jx{k}', (.03, IY1 - IY0, .006), (k * 1.0, (IY0 + IY1) / 2, .022), mat('CsFloorJoint', 0x4e483e, 0, .9), S))
    for k in range(int(IY1 - IY0) + 1): obs.append(box(f'cs_fl_jy{k}', (2 * IX, .03, .006), (0, IY0 + k, .022), mat('CsFloorJoint', 0x4e483e, 0, .9), S))
    join('cs_floor_joints', obs, S)
    # side walls with five window bays each
    WY = [1.6, 6.2, 10.8, 15.4, 20.0]; WWID, WZ0, WZ1 = 2.9, 3.0, 11.0
    obs = []
    for s in (-1, 1):
        x = s * (KX - KT / 2)
        obs.append(box(f'cs_kw_low{s}', (KT, KY1 - KY0, WZ0), (x, (KY0 + KY1) / 2, WZ0 / 2), WST(), S))
        obs.append(box(f'cs_kw_high{s}', (KT, KY1 - KY0, KH - WZ1), (x, (KY0 + KY1) / 2, (WZ1 + KH) / 2), WST(), S))
        edges = [KY0] + [e for y in WY for e in (y - WWID / 2, y + WWID / 2)] + [KY1]
        for i in range(0, len(edges), 2):
            y0, y1 = edges[i], edges[i + 1]
            obs.append(box(f'cs_kw_pier{s}{i}', (KT, y1 - y0, WZ1 - WZ0), (x, (y0 + y1) / 2, (WZ0 + WZ1) / 2), WST(), S))
            obs.append(box(f'cs_kw_buttress{s}{i}', (1.0, .9, KH - 3), (s * (KX + .5), (y0 + y1) / 2, (KH - 3) / 2), WST2(), S))
        obs.append(box(f'cs_kw_cornice{s}', (KT + .6, KY1 - KY0 + .6, .45), (x, (KY0 + KY1) / 2, KH - .2), WST2(), S))
        merlons(f'cs_kmer{s}', S, (x, KY0), (x, KY1), KH, KT + .6, -s, obs, step=1.6, w=.9, h=1.0)
    join('cs_keep_sides', obs, S)
    for s in (-1, 1):
        for j, y in enumerate(WY):
            if s > 0 and j == 2: continue          # fireplace bay
            place(stained_glass_window, S, f'cs_sgw{s}{j}', (s * (KX - KT / 2), y, WZ0), U, 1.0, w=2.2, h=WZ1 - WZ0 - .1, seed=7 + j * 3 + (s > 0))
    box('cs_fireplace_bay', (KT, WWID + .1, WZ1 - WZ0), (KX - KT / 2, WY[2], (WZ0 + WZ1) / 2), WST(), S)
    # front wall with doors, rose window, gable
    obs = []
    DW, DH = 4.4, 6.4
    obs.append(box('cs_kf_l', (KX - DW / 2, KT, KH), (-(KX + DW / 2) / 2, KY0 + KT / 2, KH / 2), WST(), S))
    obs.append(box('cs_kf_r', (KX - DW / 2, KT, KH), ((KX + DW / 2) / 2, KY0 + KT / 2, KH / 2), WST(), S))
    obs.append(box('cs_kf_top', (DW, KT, KH - DH - 2.0), (0, KY0 + KT / 2, DH + 2.0 + (KH - DH - 2.0) / 2), WST(), S))
    obs.append(box('cs_kb', (2 * KX, KT, KH), (0, KY1 - KT / 2, KH / 2), WST(), S))
    for yy, sgn in ((KY0, -1), (KY1, 1)):
        obs.append(box(f'cs_k_cornice{yy}', (2 * KX + .6, KT + .6, .45), (0, yy + sgn * -.0 + (KT / 2 if sgn < 0 else -KT / 2), KH - .2), WST2(), S))
    join('cs_keep_ends', obs, S)
    # door surround (pointed arch hood) and doors
    da = node('cs_door_arch', S, (0, KY0 - .05, 0), (U, 0, 0))
    torus('cs_door_arch_ring', DW / 2 + .2, .3, (0, DH, 0), WST2(), da, 32, 6, arc=math.pi)
    box('cs_door_tymp', (DW, .3, 2.0), (0, KY0 + .4, DH + 1.0), WOODL(), S)
    for s in (-1, 1):
        lathe(f'cs_door_col{s}', [(.25, 0), (.2, .3), (.2, DH - .3), (.3, DH - .1), (.3, DH), (0, DH)], (s * (DW / 2 + .3), KY0 - .25, 0), WST2(), S, 16)
    DOORS = []
    for s in (-1, 1):
        dl = node(f'cs_door{s}', S, (s * DW / 2, KY0 + .5, .02))
        inner = node(f'cs_door_in{s}', dl, (-s * DW / 4, 0, 0))
        box(f'cs_door_leaf{s}', (DW / 2 - .04, .16, DH - .05), (0, 0, (DH - .05) / 2), WOOD(), inner, bev=.02)
        for zz in (1.0, 3.2, 5.4): box(f'cs_door_strap{s}{zz}', (DW / 2 - .1, .2, .14), (0, 0, zz), IRON(), inner)
        torus(f'cs_door_ring{s}', .16, .03, (-s * (DW / 4 - .35), -.12, 2.6), IRON(), inner, 16, 4, rot=(U, 0, 0))
        clip(dl, 'open', 'rotation_euler', [(0, (0, 0, 0)), (.4, (0, 0, 0)), (2.0, (0, 0, -s * 1.7))])
        DOORS.append((dl, 'rotation_euler', (0, 0, 0), (0, 0, -s * 1.7)))
    rwn = node('cs_rose', S, (0, KY0 - .02, 12.6), (U, 0, 0))
    rose_window(rwn, 3.0, .5)
    rwn.scale = (1, 1, 1)
    # roof (gable along y) + gable ends
    RH = 11.0; OV = .8
    ang = math.atan2(RH, KX)
    sl = math.hypot(KX + OV, RH + OV * RH / KX)
    for s in (-1, 1):
        r = box(f'cs_roof{s}', (sl, KY1 - KY0 + 1.2, .35), (s * (KX + OV) / 2 - s * .0, (KY0 + KY1) / 2, KH + RH / 2 - OV * RH / KX / 2 + .2), ROOF(), S, rot=(0, s * ang, 0))
    for yy, sgn in ((KY0 + .3, -1), (KY1 - .3, 1)):
        mesh_obj(f'cs_gable{yy}', [(-KX, yy, KH), (KX, yy, KH), (0, yy, KH + RH)], [(0, 1, 2)], WST(), S)
        mesh_obj(f'cs_gable_b{yy}', [(-KX, yy + sgn * .5, KH), (0, yy + sgn * .5, KH + RH), (KX, yy + sgn * .5, KH)], [(0, 1, 2)], WST(), S)
    box('cs_roof_ridge', (.4, KY1 - KY0 + 1.4, .4), (0, (KY0 + KY1) / 2, KH + RH + .25), GILT(), S)
    for k in range(9): lathe(f'cs_ridge_finial{k}', [(0, 0), (.12, .1), (.04, .5), (.1, .7), (0, .9)], (0, KY0 + 1 + k * 2.75, KH + RH + .4), GILT(), S, 8)
    for s in (-1, 1):
        for j in range(3):
            y = 3 + j * 7.5
            dm = node(f'cs_dormer{s}{j}', S, (s * 6.0, y, KH + RH * (1 - 6.0 / KX) - .2))
            box(f'cs_dorm_body{s}{j}', (2.2, 1.6, 2.2), (s * .2, 0, 1.0), WST(), dm)
            box(f'cs_dorm_win{s}{j}', (.1, .9, 1.3), (s * 1.32, 0, 1.0), WINLIT(), glow_on(node(f'cs_dorm_g{s}{j}', dm), 1.0 + j * .2))
            cone_roof(f'cs_dorm_roof{s}{j}', dm, s * .2, 0, 2.1, 1.0, 2.2, .3)
    # turrets on the keep corners and the great tower
    for k, (x, y, r, h, rh) in enumerate(((-KX - .6, KY0 - .6, 2.4, 26, 8), (KX + .6, KY0 - .6, 2.4, 26, 8), (-KX - .6, KY1 + .6, 2.6, 30, 9), (KX + .6, KY1 + .6, 2.6, 30, 9))):
        round_tower(f'cs_kturret{k}', S, x, y, r, h, rh, (0xe6a826, 0xc4202e)[k % 2])
    GTY = KY1 + 6.5
    gt = round_tower('cs_great_tower', S, 0, GTY, 6.0, 40, 16, 0x2a4ed8)
    # great tower balcony + clock-like oculus
    bal = node('cs_gt_balcony', S, (0, GTY, 30))
    annulus('cs_gt_bal_deck', bal, 6.0, 7.4, -.3, 0, WST2(), 48)
    for k in range(48):
        a = k * 2 * math.pi / 48
        stick(f'cs_gt_bal_post{k}', (7.25 * math.cos(a), 7.25 * math.sin(a), 0), (7.25 * math.cos(a), 7.25 * math.sin(a), 1.0), .06, WST2(), bal, 6)
    torus('cs_gt_bal_rail', 7.25, .08, (0, 0, 1.0), WST2(), bal, 48, 6)
    og = glow_on(node('cs_gt_oculus', S, (0, GTY - 6.0, 24)), 1.5)
    cyl('cs_gt_oculus_glass', 1.4, .1, (0, 0, 0), WINLIT(), og, 32, rot=(U, 0, 0))
    torus('cs_gt_oculus_ring', 1.5, .18, (0, GTY - 6.05, 24), GILT(), S, 32, 6, rot=(U, 0, 0))
    # banners on the keep facade
    for k, x in enumerate((-8.5, 8.5)):
        place(hanging_banner, S, f'cs_facade_banner{k}', (x, KY0 - .45, 15.5), 0, 1.0, col=(0x8e1c26, 0x1c3a8e)[k], label='KURO', L=7.0, W=2.0)
    # ---------------- great hall interior
    HZ = 10.0   # vault springing
    bm = bmesh.new(); N = 28; ys = [IY0, IY1]
    V = [[bm.verts.new((IX * math.cos(math.pi * i / N), y, HZ + IX * .75 * math.sin(math.pi * i / N))) for i in range(N + 1)] for y in ys]
    for i in range(N): bm.faces.new((V[0][i], V[0][i + 1], V[1][i + 1], V[1][i]))
    vo = from_bm('cs_vault', bm, VAULT(), S); shade(vo, True, 40)
    for yy in (IY0 + .01, IY1 - .01):
        bmx = bmesh.new(); c = bmx.verts.new((0, yy, HZ)); ring = [bmx.verts.new((IX * math.cos(math.pi * i / N), yy, HZ + IX * .75 * math.sin(math.pi * i / N))) for i in range(N + 1)]
        for i in range(N): bmx.faces.new((c, ring[i], ring[i + 1]))
        from_bm(f'cs_vault_end{yy:.0f}', bmx, VAULT(), S)
    obs = []
    for k in range(9):
        y = IY0 + .3 + k * (IY1 - IY0 - .6) / 8
        arc = [(IX * .99 * math.cos(math.pi * i / 20), y, HZ + IX * .75 * .99 * math.sin(math.pi * i / 20)) for i in range(21)]
        obs.append(tube(f'cs_rib{k}', arc, .14, WST2(), S, 6))
    for i in (4, 8, 10, 12, 16):
        p = [(IX * .99 * math.cos(math.pi * i / 20), y, HZ + IX * .75 * .99 * math.sin(math.pi * i / 20)) for y in (IY0, IY1)]
        obs.append(tube(f'cs_rib_l{i}', p, .1, WST2(), S, 6))
    join('cs_ribs', obs, S)
    obs = []
    for k in range(90):
        a = rnd.uniform(.15, math.pi - .15); y = rnd.uniform(IY0 + .5, IY1 - .5)
        obs.append(sphere(f'cs_star{k}', .07, (IX * .985 * math.cos(a), y, HZ + IX * .75 * .985 * math.sin(a)), GILT(), S, 6, 4))
    join('cs_stars', obs, S)
    # arcades
    obs = []
    for s in (-1, 1):
        for k in range(6):
            y = IY0 + 2.2 + k * 3.8
            obs.append(lathe(f'cs_col{s}{k}', [(.5, 0), (.45, .3), (.32, .5), (.3, 7.4), (.42, 7.6), (.5, 7.9), (0, 7.9)], (s * 8.0, y, 0), WST2(), S, 16))
            if k < 5:
                pts = [(s * 8.0, y + 1.9 - 1.9 * math.cos(t), 7.9 + 1.6 * math.sin(t)) for t in [math.pi * i / 12 for i in range(13)]]
                obs.append(tube(f'cs_arcade{s}{k}', pts, .22, WST2(), S, 6))
        obs.append(box(f'cs_arcade_beam{s}', (.5, IY1 - IY0 - 2, .5), (s * 8.0, (IY0 + IY1) / 2, 9.75), WST2(), S))
    join('cs_arcades', obs, S)
    # minstrels' gallery over the doors
    box('cs_mgallery', (2 * IX, 2.6, .35), (0, IY0 + 1.3, 7.0), WOOD(), S)
    obs = []
    for k in range(40):
        x = -IX + .3 + k * (2 * IX - .6) / 39
        obs.append(lathe(f'cs_mg_bal{k}', [(.06, 0), (.09, .2), (.05, .5), (.08, .8), (.05, .9), (0, .9)], (x, IY0 + 2.5, 7.17), WOODL(), S, 8))
    join('cs_mg_balusters', obs, S)
    box('cs_mg_rail', (2 * IX, .16, .1), (0, IY0 + 2.5, 8.1), WOOD(), S)
    for s in (-1, 1): box(f'cs_mg_post{s}', (.4, .4, 7.0), (s * 3.2, IY0 + 2.4, 3.5), WOOD(), S)
    # carpet, table, throne
    box('cs_carpet', (3.0, IY1 - IY0 - 2.0, .015), (0, (IY0 + IY1) / 2 - .5, .03), RED(), S)
    for s in (-1, 1): box(f'cs_carpet_trim{s}', (.12, IY1 - IY0 - 2.0, .017), (s * 1.45, (IY0 + IY1) / 2 - .5, .031), GILT(), S)
    place(banquet_table, S, 'cs_table', (0, 9.6, .02), 0, 1.0, L=12.0)
    for k in range(3):
        box(f'cs_dais{k}', (7.0 - k * 1.4, 3.4 - k * .7, .3), (0, IY1 - 1.7 + k * .35, .15 + k * .3), WST2(), S, bev=.03)
    th = node('cs_throne', S, (0, IY1 - 1.2, .9), (0, 0, math.pi))
    box('cs_th_seat', (1.2, .9, .5), (0, 0, .25), RED(), th, bev=.05)
    box('cs_th_base', (1.3, 1.0, .25), (0, 0, .12), GILT(), th, bev=.03)
    box('cs_th_back', (1.3, .2, 2.4), (0, -.5, 1.4), GILT(), th, bev=.05)
    box('cs_th_back_panel', (.9, .05, 1.7), (0, -.38, 1.35), RED(), th)
    for s in (-1, 1):
        box(f'cs_th_arm{s}', (.15, .9, .5), (s * .62, 0, .75), GILT(), th, bev=.04)
        lathe(f'cs_th_spire{s}', [(0, 0), (.1, 0), (.04, .5), (0, .55)], (s * .55, -.5, 2.6), GILT(), th, 10)
    lathe('cs_th_crown', [(0, 0), (.25, 0), (.3, .2), (.2, .3), (0, .45)], (0, -.5, 2.6), GILT(), th, 16)
    for k, x in enumerate((-3.6, 3.6)):
        place(hanging_banner, S, f'cs_hall_banner{k}', (x, IY1 - .15, 9.0), 0, 1.0, col=(0x8e1c26, 0x1c3a8e)[k], label='KURO', L=6.5, W=1.8)
    # fireplace, armour, torches, chandeliers
    place(castle_fireplace, S, 'cs_fireplace', (IX - .6, WY[2], .02), -U, 1.0)
    for s in (-1, 1):
        for j in range(4):
            y = (WY[j] + WY[j + 1]) / 2
            place(suit_of_armor, S, f'cs_armor{s}{j}', (s * (IX - .6), y, .02), -s * U, 1.0)
            place(wall_torch, S, f'cs_torch{s}{j}', (s * IX, y, 4.2), -s * U, 1.0, t0=.5 + .15 * j)
    for k, y in enumerate((4.2, 8.2, 12.2, 16.2)):
        place(candle_corona, S, f'cs_chandelier{k}', (0, y, HZ + IX * .75 - .2), 0, 1.0, chain=HZ + IX * .75 - .2 - 6.8)
    # ---------------- fly-through (28 s, world coordinates)
    E = G + 1.75
    flycam(rt, [(0, (0, -100, G + 12), (U - .02, 0, 0)), (4, (0, -78, G + 6), (U + .02, 0, 0)), (7.5, (0, -56, E + .3), (U + .06, 0, 0)),
                (10, (0, -40, E), (U + .06, 0, 0)), (12, (0, -26, E), (U + .04, 0, 0)), (14.5, (0, -12, E), (U + .3, 0, 0)),
                (16.5, (0, -6, E), (U + .12, 0, 0)), (19, (0, 1.5, E), (U + .05, 0, 0)), (23, (0, 12.5, G + 2.4), (U + .02, 0, 0)),
                (25.5, (0, 13.0, G + 2.6), (U + .5, 0, 0)), (28, (0, 10.2, G + 2.0), (U + .95, 0, 0))],
           DOORS, (15.0, 16.8))
    clip(db, 'flythrough', 'rotation_euler', [(0, (-U, 0, 0)), (1.0, (-U, 0, 0)), (5.0, (0, 0, 0)), (28, (0, 0, 0))])
    clip(pc, 'flythrough', 'location', [(0, (0, 0, 0)), (4.5, (0, 0, 0)), (7.5, (0, 0, 6.6)), (28, (0, 0, 6.6))])
    finish(3.0, rest_t=8.0)
castle.keep_origin = True

ASSETS = {'ka_lm_castle': castle, 'ka_suit_of_armor': suit_of_armor, 'ka_banquet_table': banquet_table, 'ka_castle_fireplace': castle_fireplace,
          'ka_wall_torch': wall_torch_prop, 'ka_portcullis': portcullis_prop, 'ka_drawbridge': drawbridge_prop, 'ka_tower_pennant': tower_pennant}
if __name__ == '__main__': run(ASSETS)
