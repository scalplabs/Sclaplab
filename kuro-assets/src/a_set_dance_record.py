"""Walk-in sets for idol / music stories: a dance practice studio and a recording studio.
ka_set_dance_studio: KURO 연습실 (about 10 x 8 m): a full mirror wall with a ballet barre, a sprung wood floor with tape
  marks for positions, a speaker stack and an amp, a laptop on a stool, a water-bottle line along the wall, gym bags and
  towels, a wall clock, LED ceiling panels and a coloured accent strip.  Clips: 'illuminate', 'party' (RGB strip cycles),
  'speaker' (woofer cones pump).
ka_set_recording_studio: KURO 녹음실 (about 8 x 6 m): a control room with a long mixing console, faders, two monitors, a
  computer screen with waveforms, nearfield speakers, a producer chair, acoustic foam panels, a glass window into a vocal
  booth with a condenser mic, pop filter, music stand and headphones, an 'on air / recording' light and a sofa.
  Clips: 'illuminate', 'record' (recording light on and level meters bounce), 'faders' (faders move).
All names fictional (KURO).  run: python3 a_set_dance_record.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair

PI = math.pi
OFF = (.001, .001, .001)

def speaker(name, parent, loc, rz, w=.6, h=1.0, cones=None):
    g = node(name, parent, loc, (0, 0, rz))
    rbox(f'{name}_box', (w, .5, h), (0, 0, h / 2), M_blackmatte(), g, .02)
    for q, (z, r) in enumerate(((h * .3, w * .38), (h * .75, w * .16))):
        c = node(f'{name}_cone{q}', g, (0, -.25, z))
        lathe(f'{name}_cone{q}_m', [(0, -.04), (r * .3, -.03), (r, 0), (r * 1.08, .005)], (0, 0, 0), mat('DS_Cone', 0x2a2a2e, 0, .6), c, 20).rotation_euler = (PI / 2, 0, 0)
        if cones is not None and q == 0: cones.append(c)
    return g

def dance_studio(rt):
    X0, X1, Y0, Y1, H = -5, 5, -4, 4, 3.0
    box('floor', (10, 8, .04), (0, 0, -.02), mat('DS_Floor', 0xffffff, 0, .3, tex='wood_oak_col.jpg', coat=.6), rt)
    box('ceiling', (10, 8, .04), (0, 0, H + .02), mat('DS_Ceil', 0x1a1a1e, 0, .8), rt)
    wm = mat('DS_Wall', 0x2a2a30, 0, .7)
    wall('w_back', (X0, Y1), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(8.6, 9.6, 0, 2.2)], z1=H, m=wm, t=.12)
    # mirror wall on +y
    box('mirror', (9.6, .02, 2.4), (0, Y1 - .07, 1.35), mat('DS_Mirror', 0xffffff, 1, .02), rt)
    for k in range(7): box(f'mirror_seam{k}', (.01, .025, 2.4), (-4.8 + k * 1.6, Y1 - .08, 1.35), M_satin(), rt)
    stick('barre', (-4.6, Y1 - .35, 1.0), (4.6, Y1 - .35, 1.0), .025, mat('DS_Barre', 0xd8b080, 0, .4), rt, 10)
    for k in range(5): stick(f'barre_br{k}', (-4 + k * 2, Y1 - .07, 1.0), (-4 + k * 2, Y1 - .35, 1.0), .015, M_chrome(), rt, 6)
    # tape marks
    tape = mat('DS_Tape', 0xf0d020, 0, .6)
    r = random.Random(2)
    for k in range(9):
        x = -3 + (k % 3) * 3; y = -1.8 + (k // 3) * 1.6
        box(f'tape{k}a', (.25, .04, .003), (x, y, .002), tape, rt); box(f'tape{k}b', (.04, .25, .003), (x, y, .002), tape, rt)
    # speakers + amp + laptop
    cones = []
    for s in (-1, 1): speaker(f'spk{s}', rt, (s * 4.2, Y1 - .7, 0), 0, cones=cones)
    rbox('amp', (.5, .4, .25), (-3.4, Y1 - .7, .13), M_blackmatte(), rt, .02)
    cyl('lt_stool', .2, .05, (3.0, Y1 - .8, .65), mat('DS_Stool', 0x1a1a1a, 0, .5), rt, 16)
    stick('lt_stool_col', (3.0, Y1 - .8, 0), (3.0, Y1 - .8, .63), .025, M_satin(), rt, 8)
    rbox('laptop', (.34, .24, .015), (3.0, Y1 - .8, .685), M_satin(), rt, .005)
    box('laptop_lid', (.34, .01, .23), (3.0, Y1 - .68, .8), M_satin(), rt, rot=(.25, 0, 0))
    box('laptop_screen', (.32, .003, .21), (3.0, Y1 - .69, .8), mat('DS_Screen', 0x6a8ad0, 0, .2, emit=0x6a8ad0, emit_s=1.5), rt, rot=(.25, 0, 0))
    # water bottles along left wall + bags
    for k in range(8): lathe(f'bottle{k}', [(0, 0), (.035, 0), (.035, .2), (.013, .25), (0, .25)], (X0 + .25, -3 + k * .4, 0), mat(f'DS_Bottle{k % 3}', (0xd8ecf8, 0xf0a0c0, 0xa0e0c0)[k % 3], 0, .1, transm=.6, alpha=.6), rt, 10)
    for k in range(4): rbox(f'gymbag{k}', (.6, .3, .3), (X0 + .5, .6 + k * .8, .15), mat(f'DS_Bag{k % 3}', (0x1a1a1a, 0x3a3a6a, 0xe8e8e8)[k % 3], 0, .6), rt, .1)
    for k in range(3): box(f'towel{k}', (.4, .6, .02), (X0 + .5, 3.0 + k * .02 - .6 * k, .32), mat(f'DS_Towel{k}', (0xf4f4f0, 0xf0c0d0, 0x8ab0e0)[k], 0, .9), rt)
    sign('ds_name', ['KURO ENT.  PRACTICE ROOM A'], 2.6, .3, (0, Y0 + .07, 2.6), (20, 20, 24), (255, 255, 255), rt, rot=(0, 0, PI), res=(1100, 127), emit=.8)
    sign('ds_clock', ['23:58'], .5, .2, (X1 - .07, 0, 2.5), (10, 10, 12), (60, 255, 120), rt, rot=(0, 0, -PI / 2), res=(500, 200))
    lights = node('lights', rt)
    for x in (-3, 0, 3):
        for y in (-2, 1): box(f'panel{x}{y}', (1.2, 1.2, .02), (x, y, H - .01), glow('DS_Panel', 0xf4f8ff, 12), lights)
    lights.scale = OFF
    strip = []
    for k, c in enumerate((0xff2a8a, 0x2a8aff, 0x8aff2a)):
        s_ = node(f'strip{k}', rt)
        box(f'strip{k}_m', (9.8, .03, .03), (0, Y1 - .1, H - .08), glow(f'DS_Strip{c:06x}', c, 20), s_)
        box(f'strip{k}_m2', (9.8, .03, .03), (0, Y0 + .1, H - .08), glow(f'DS_Strip{c:06x}', c, 20), s_)
        if k: s_.scale = OFF
        strip.append(s_)
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, s_ in enumerate(strip):
        keys = []
        for i in range(25):
            t = i * D_ / 24; keys.append((t, (1, 1, 1) if (i // 2) % 3 == k else OFF))
        clip(s_, 'party', 'scale', keys)
    for c in cones: clip(c, 'speaker', 'location', [(t, (0, -.25 - (.015 if int(t * 8) % 2 else 0), c.location.z)) for t in [i / 8 for i in range(33)]])
    return rt

def waveform(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(20, 22, 28))
    r = random.Random(3)
    for tr in range(6):
        y0 = 30 + tr * 80; d.rectangle([0, y0, W, y0 + 70], fill=(30, 34, 44))
        c = ((90, 200, 255), (255, 140, 90), (140, 255, 140), (255, 220, 90), (200, 140, 255), (255, 120, 180))[tr]
        for x in range(120, W, 3):
            a = abs(math.sin(x / 40 + tr)) * 25 * r.uniform(.5, 1.0)
            d.line([(x, y0 + 35 - a), (x, y0 + 35 + a)], fill=c)
        d.rectangle([0, y0, 110, y0 + 70], fill=(44, 48, 60))
    d.line([(W * .62, 0), (W * .62, H_)], fill=(255, 255, 255), width=3)

def recording_studio(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 2.8
    box('floor', (8, 6, .04), (0, 0, -.02), mat('RS_Floor', 0xffffff, 0, .5, tex='carpet_gray_col.jpg', ntex='carpet_gray_nrm.jpg', nstr=1), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('RS_Ceil', 0x1a1a1e, 0, .8), rt)
    wm = mat('RS_Wall', 0x3a3a44, 0, .8)
    wall('w_back', (X0, Y1), (X1, Y1), rt, [(2.0, 6.0, .9, 2.2)], z1=H, m=wm, t=.2)
    wall('w_left', (X0, Y0), (X0, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_right', (X1, Y0), (X1, Y1), rt, z1=H, m=wm, t=.12)
    wall('w_front', (X0, Y0), (X1, Y0), rt, [(.4, 1.4, 0, 2.1)], z1=H, m=wm, t=.12)
    box('booth_glass', (4.0, .03, 1.3), (0, Y1, 1.55), mat('RS_Glass', 0xd8e4ec, 0, .02, transm=.9, alpha=.12), rt)
    # foam panels
    foam = mat('RS_Foam', 0x2a2a34, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=3)
    for sx in (-1, 1):
        for k in range(4):
            for z in (1.0, 1.9): box(f'foam{sx}{k}{z}', (.06, .6, .6), (sx * (X1 - .09), -2.0 + k * 1.2, z), foam, rt)
    # console
    cs = node('console', rt, (0, 1.6, 0))
    rbox('cs_body', (3.2, .9, .8), (0, 0, .4), M_walnut(), cs, .03)
    box('cs_surface', (3.0, .8, .03), (0, -.02, .84), M_blackmatte(), cs, rot=(.18, 0, 0))
    faders = []
    r = random.Random(5)
    for k in range(24):
        x = -1.4 + k * .12
        box(f'fd_slot{k}', (.01, .2, .005), (x, -.25, .82), mat('RS_Slot', 0x0a0a0a, 0, .5), cs, rot=(.18, 0, 0))
        fd = node(f'fader{k}', cs, (x, -.25 + r.uniform(-.08, .08), .83))
        rbox(f'fd_cap{k}', (.03, .04, .025), (0, 0, 0), mat('RS_Fader', 0xd8d8dc, .3, .4), fd, .005)
        faders.append(fd)
        for q in range(4): cyl(f'knob{k}{q}', .012, .02, (x, .0 + q * .08, .87 + q * .014), mat(f'RS_Knob{q}', (0xd82a2a, 0x2a6ad8, 0xf0c020, 0xd8d8dc)[q], .2, .4), cs, 8)
    meters = node('meters', cs)
    for k in range(24): box(f'meter{k}', (.04, .01, .25), (-1.4 + k * .12, .33, 1.05), glow('RS_Meter', 0x40ff60, 6), meters)
    meters.scale = (1, 1, .2)
    # monitors + screen
    for s in (-1, 1): rbox(f'monitor{s}', (.6, .05, .38), (s * .5, 1.95, 1.35), M_blackgloss(), rt, .01, rot=(0, 0, -s * .2))
    plane_uv('daw', .56, .34, (.5, 1.92, 1.35), mat('RS_DAW', 0xffffff, 0, .2, tex=_tex('rs_daw.jpg', (900, 520), waveform), emit_tex=True, emit_s=2), rt, rot=(0, 0, -.2))
    plane_uv('daw2', .56, .34, (-.5, 1.92, 1.35), mat('RS_DAW', 0xffffff, 0, .2, tex='rs_daw.jpg', emit_tex=True, emit_s=2), rt, rot=(0, 0, .2))
    for s in (-1, 1):
        speaker(f'nearfield{s}', rt, (s * 1.4, 1.8, .9), s * -.3, w=.22, h=.34)
    exec_chair('producer_chair', rt, (0, .6, 0), PI, 0x1a1410, 1.2)
    # booth beyond
    box('booth_floor', (4.2, 2.6, .04), (0, Y1 + 1.4, -.02), mat('RS_Floor', 0xffffff, 0, .5, tex='carpet_gray_col.jpg'), rt)
    for sx in (-1, 1): box(f'booth_wall{sx}', (.1, 2.6, H), (sx * 2.1, Y1 + 1.4, H / 2), foam, rt)
    box('booth_back', (4.2, .1, H), (0, Y1 + 2.7, H / 2), foam, rt)
    box('booth_ceil', (4.2, 2.6, .04), (0, Y1 + 1.4, H), mat('RS_Ceil', 0x1a1a1e, 0, .8), rt)
    mic = node('mic', rt, (0, Y1 + 1.4, 0))
    for q in range(3): stick(f'mic_leg{q}', (0, 0, .1), (.35 * math.cos(q * 2.1), .35 * math.sin(q * 2.1), 0), .012, M_blackmatte(), mic, 6)
    stick('mic_pole', (0, 0, .1), (0, 0, 1.55), .015, M_blackmatte(), mic, 6)
    torus('mic_shock', .07, .006, (0, 0, 1.6), M_chrome(), mic, 16, 4, rot=(PI / 2, 0, 0))
    lathe('mic_body', [(0, -.1), (.035, -.1), (.035, .06), (.03, .1), (0, .12)], (0, 0, 1.6), mat('RS_Mic', 0xc8a050, 1, .3), mic, 16)
    cyl('pop_filter', .08, .005, (0, -.18, 1.65), mat('RS_Pop', 0x1a1a1a, 0, .6, alpha=.5), mic, 18, rot=(PI / 2, 0, 0))
    torus('headphones', .09, .012, (.4, .2, 1.2), M_blackmatte(), mic, 16, 6, rot=(0, PI / 2, 0), arc=PI)
    stick('stand', (-.5, -.3, 0), (-.5, -.3, 1.1), .012, M_blackmatte(), mic, 6)
    box('stand_desk', (.4, .03, .3), (-.5, -.33, 1.2), M_blackmatte(), mic, rot=(.5, 0, 0))
    box('lyrics', (.3, .005, .22), (-.5, -.355, 1.21), mat('RS_Paper', 0xf8f8f0, 0, .7), mic, rot=(.5, 0, 0))
    # sofa + rec light
    sf = node('sofa', rt, (-2.4, -2.0, 0))
    lm_ = mat('RS_Sofa', 0x4a2a1a, 0, .45, coat=.3)
    rbox('sf_seat', (2.0, .8, .4), (0, 0, .25), lm_, sf, .06); rbox('sf_back', (2.0, .22, .5), (0, -.35, .65), lm_, sf, .06)
    rec = node('rec_light', rt)
    box('rec_box', (.6, .08, .2), (0, Y1 - .12, 2.45), M_blackmatte(), rt)
    sign('rs_rec_lit', ['● REC'], .55, .16, (0, Y1 - .165, 2.45), (230, 20, 30), (255, 255, 255), rec, res=(500, 145), emit=8)
    rec.scale = OFF
    sign('rs_name', ['KURO SOUND  STUDIO B'], 2.0, .25, (-2.4, Y0 + .07, 2.4), (20, 20, 24), (220, 200, 150), rt, rot=(0, 0, PI), res=(1000, 125), emit=.4)
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5): cyl(f'down{x}', .07, .01, (x, -.5, H - .005), glow('RS_Down', 0xffd8b0, 90), lights, 12)
    box('booth_light', (1.0, 1.0, .02), (0, Y1 + 1.4, H - .02), glow('RS_Booth', 0xffe0c0, 30), lights)
    box('cs_led', (3.0, .02, .02), (0, 1.12, .1), glow('RS_CsLED', 0x6a8aff, 10), lights)
    for sx in (-1, 1): box(f'wash{sx}', (.03, 5.6, .03), (sx * (X1 - .15), 0, H - .1), glow('RS_Wash', 0xffb070, 15), lights)
    box('desk_lamp', (.3, .3, .02), (0, 1.3, 2.2), glow('RS_Desk', 0xfff0d8, 20), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(rec, 'record', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(meters, 'record', 'scale', [(t, (1, 1, max(.05, abs(math.sin(t * 9)) * random.Random(int(t * 10)).uniform(.4, 1)))) for t in [i * .1 for i in range(41)]])
    for k, fd in enumerate(faders):
        p = tuple(fd.location); clip(fd, 'faders', 'location', [(0, p), (1.0, p), (2.5, (p[0], -.25 + .08 * math.sin(k), p[2])), (D_, (p[0], -.25 + .08 * math.sin(k), p[2]))])
    return rt

for f in (dance_studio, recording_studio): f.keep_origin = True
ASSETS = {'ka_set_dance_studio': dance_studio, 'ka_set_recording_studio': recording_studio}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
