"""Named Yeouido buildings added from the December 2026 research (research/yeouido_areas.md), in a GLB of their own
because the island GLB sits near GitHub's 100 MB cap. Load ka_set_yeouido_named together with ka_set_yeouido.

Brighten Yeouido (former MBC site, Gukjegeumyung-ro 39, beside The Hyundai and IFC Mall): two 49-floor apartment
towers and a 49-floor officetel tower (to 168.8 m), and Anchor One, a 32-floor office (165.6 m). The towers are
turned 45 degrees for the river views; the homes have glass-railing balconies on every floor; the lower floors carry
jagged, cogwheel-like terraces that step in and out; Brighten Square is a terraced retail podium (B1-3F) with a
landscaped garden open to the street."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
from a_yd_kit import _edges
from lm_common import run
from mathutils import Vector

RAILG = lambda: M('BalconyGlass', 0x9fb6bf, 0, .03, alpha=.3, double=True)
SLABW = lambda: M('BalconySlab', 0xe9e8e3, 0, .55)
PLANTER = lambda: M('TerracePlanting', 0x5f7a45, 0, .9, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=.8)
CROWNL = lambda: M('BrightenCrown', 0xf6f3ea, 0, .4, emit=0xfff2dc, emit_s=3.0)

def balconies(b, poly, z0, floors, fh, depth=1.6, rnd=None, jag_floors=0):
    """a balcony slab with a glass railing on every floor; the lowest jag_floors get deeper, uneven terraces"""
    for f in range(floors):
        z = z0 + f * fh
        for a, c, eh, nrm, L in _edges(poly):
            d = depth
            if f < jag_floors and rnd is not None and rnd.random() < .6: d = rnd.uniform(3.0, 6.0)
            a0, c0 = a - eh * .2, c + eh * .2
            p = [Vector((a0.x, a0.y)), Vector((c0.x, c0.y)), Vector((c0.x, c0.y)) + nrm * d, Vector((a0.x, a0.y)) + nrm * d]
            b.face([(q.x, q.y, z + .25) for q in p], [(q.x / 3, q.y / 3) for q in p], SLABW())
            b.quad_uvm([(p[3].x, p[3].y, z), (p[2].x, p[2].y, z), (p[2].x, p[2].y, z + .25), (p[3].x, p[3].y, z + .25)], SLABW(), 1.0)
            b.quad_uvm([(p[3].x, p[3].y, z + .25), (p[2].x, p[2].y, z + .25), (p[2].x, p[2].y, z + 1.35), (p[3].x, p[3].y, z + 1.35)], RAILG(), 1.0)
            if d > 2.5:   # terrace planting along the outer edge
                m = (p[2] + p[3]) / 2 - nrm * .5
                b.box((m.x, m.y, z + .6), (L * .8, .7, .7), PLANTER(), rz=math.atan2(eh.y, eh.x))

def tower(n, name, cx, cy, w, d, floors, style, fh, rnd, homes=True, crown_h=0.0):
    poly = chamfer(cx, cy, w, d, 4.0, math.radians(45))
    ob, ztop = office(n, name, poly, floors, style, rnd, fh=fh, lobby_h=8.0, crown='frame' if not homes else None)
    b = B()
    if homes: balconies(b, poly, 8.0 + fh, floors - 1, fh, 1.6, rnd, jag_floors=7)
    else:     # office: deep vertical fins
        for a, c, eh, nrm, L in _edges(poly):
            k = int(L / 1.6)
            for i in range(1, k):
                p = a + eh * (L * i / k) + nrm * .35
                b.box((p.x, p.y, (8 + ztop) / 2), (.12, .7, ztop - 8.5), M('AnchorFin', 0xc9ced2, .6, .35), rz=math.atan2(eh.y, eh.x))
    # lit crown band: the tops are lit at night
    pin = inset(poly, -.3)
    b.prism(pin, ztop - 1.2, ztop - .4, (CROWNL(), (8, 1)))
    b.done(name + '_detail', n)
    return poly, ztop

def brighten(rt):
    reset_protos(); rnd = random.Random(1231)
    n = bpy.data.objects.new('yd_brighten', None); link(n, rt); n.location = (0, 0, 0)
    # Brighten Square: terraced retail podium wrapping the four towers, with a garden in the middle
    b = B(); cx, cy = 676, 140
    tiers = [((cx, cy), 280, 190, 0.0, 5.0), ((cx, cy + 6), 250, 160, 5.0, 9.5), ((cx + 4, cy + 10), 214, 132, 9.5, 14.0)]
    for (px, py), w, d, z0, z1 in tiers:
        poly = rect(px, py, w, d)
        b.prism(poly, z0, z1, (fmat('shop'), TILE['shop']), zref=z0)
        b.face([(x, y, z1) for x, y in poly], [(x / 4, y / 4) for x, y in poly], M('TerraceDeck', 0xb7b0a4, 0, .7, tex='paving_col.jpg', ntex='paving_nrm.jpg', nstr=.4))
        for a, c, eh, nrm, L in _edges(poly):
            k = int(L / 9)
            for i in range(k):   # planter boxes and lit glass balustrade along each terrace edge
                p = a + eh * (L * (i + .5) / k) - nrm * 1.0
                b.box((p.x, p.y, z1 + .45), (6.0, 1.2, .9), PLANTER(), rz=math.atan2(eh.y, eh.x))
            b.quad_uvm([(a.x, a.y, z1), (c.x, c.y, z1), (c.x, c.y, z1 + 1.1), (a.x, a.y, z1 + 1.1)], RAILG(), 1.0)
    storefront(b, rect(cx, cy, 280, 190), 5.0, random.Random(7))
    b.done('yd_brighten_square', n)
    # garden court on the podium roof between the towers
    for k in range(28):
        x, y = cx + rnd.uniform(-90, 95), cy + rnd.uniform(-50, 60)
        tree_real(n, (x, y, 14.0), rnd.uniform(0, 6.3), rnd.choice(['zelkova', 'cherry', 'park']), rnd.uniform(.6, .85))
    # the four towers, turned 45 degrees
    tower(n, 'yd_brighten_101', 596, 96, 34, 26, 49, 'cw_silver', 3.25, rnd)
    tower(n, 'yd_brighten_102', 606, 192, 34, 26, 49, 'cw_silver', 3.3, rnd)
    tower(n, 'yd_brighten_103', 764, 200, 30, 24, 46, 'cw_silver', 3.2, rnd)              # officetel
    tower(n, 'yd_anchor_one', 760, 84, 44, 34, 32, 'cw_blue', 4.85, rnd, homes=False)    # office
    t = text('yd_anchor_sign', 'ANCHOR ONE', 2.4, (760, 84 - 22, 12), SIGNW(), n, .15)
    text('yd_brighten_sign', 'BRIGHTEN YEOUIDO', 2.6, (676, 140 - 95.3, 3.3), SIGNW(), n, .15)
    rest(0)

brighten.keep_origin = True
ASSETS = {'ka_set_yeouido_named': brighten}
if __name__ == '__main__': run(ASSETS)
