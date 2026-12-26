"""Sets: a hospital outpatient consulting room and an ultrasound room.
ka_set_clinic_room: KURO 대학병원 내과 진료실 (5 x 4 m): a doctor's desk with two monitors (chart and CT slices), an X-ray
  light box, an exam couch with a paper roll behind a ceiling curtain, a patient chair and stool, a blood-pressure
  monitor, a sink with sanitiser, a stethoscope and a name plate.  Clips: 'illuminate', 'xray' (the light box lights a
  chest film), 'curtain' (the curtain slides along its track), 'scan' (CT slices flip on the monitor).
ka_set_ultrasound: KURO 여성병원 ultrasound room (5 x 4.5 m), dimly lit: an exam bed, an ultrasound cart with a monitor
  and probe, a wall screen mirroring the scan for the patient, a partner's chair, a curtain, gel and tissues.
  Clips: 'illuminate' (dim working light), 'scan' (probe glides, sonogram frames change), 'heartbeat' (the heart
  marker pulses), 'print' (a sonogram print slides out).
All names fictional (KURO).  run: python3 a_set_clinic_ultrasound.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, tile_tex, exec_chair, FK

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def xray_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(8, 10, 14)); r = random.Random(3)
    for k in range(40, 0, -1):  # torso glow
        c = int(20 + (40 - k) * 1.6); d.ellipse([W / 2 - k * 6, H_ * .15 - k, W / 2 + k * 6, H_ * .95 + k], fill=(c, c, c + 4))
    for sx in (-1, 1):  # lungs (darker)
        d.ellipse(sorted([W / 2 + sx * 30, W / 2 + sx * 200])[:1] + [H_ * .22] + sorted([W / 2 + sx * 30, W / 2 + sx * 200])[1:] + [H_ * .78], fill=(26, 28, 32))
        for q in range(10):  # ribs
            y = H_ * .24 + q * 34; d.arc([W / 2 - 210, y - 40, W / 2 + 210, y + 60], 200 if sx < 0 else 270, 270 if sx < 0 else 340, fill=(150, 150, 154), width=7)
    d.rectangle([W / 2 - 14, H_ * .12, W / 2 + 14, H_ * .92], fill=(170, 170, 172))  # spine
    d.ellipse([W / 2 - 40, H_ * .45, W / 2 + 90, H_ * .72], fill=(110, 110, 114))   # heart shadow
    d.text((20, 20), 'KURO 대학병원  PA', font=ImageFont.truetype(FK, 22), fill=(200, 200, 200))

def ct_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(0, 0, 0))
        s = 1 - abs(k - 1) * .12
        d.ellipse([W * .18, H_ * .14 * s + 20, W * .82, H_ * .86], fill=(110, 110, 110)); d.ellipse([W * .22, H_ * .2, W * .78, H_ * .8], fill=(60, 60, 60))
        for sx in (-1, 1): d.ellipse([W / 2 + sx * 40 - (60 if sx > 0 else 160), H_ * .3, W / 2 + sx * 40 + (160 if sx > 0 else 60), H_ * .7], fill=(22, 22, 22))
        d.ellipse([W / 2 - 22, H_ * .64, W / 2 + 22, H_ * .74], fill=(220, 220, 220))
        d.text((10, 10), f'CT  {12 + k * 4} / 64', font=ImageFont.truetype(FK, 18), fill=(220, 220, 120))
    return fn

def chart_fn(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 240, 246)); d.rectangle([0, 0, W, 40], fill=(30, 80, 150))
    d.text((12, 8), 'KURO 진료 시스템 · 외래', font=ImageFont.truetype(FK, 22), fill=(255, 255, 255))
    for q in range(9): d.rectangle([20, 60 + q * 36, W - 20, 84 + q * 36], fill=(255, 255, 255) if q % 2 else (226, 232, 240))
    d.text((30, 64), '환자번호 1027-0315   예약 10:20', font=ImageFont.truetype(FK, 18), fill=(40, 40, 60))

def clinic_room(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2, 2, 2.7
    uv_box(box('floor', (5, 4, .04), (0, 0, -.02), mat('CL_Floor', 0xffffff, 0, .3, tex=_tex('cl_floor.jpg', (512, 512), tile_tex((214, 220, 222), (190, 196, 198), 2)), coat=.6), rt), 1.4)
    box('ceiling', (5, 4, .04), (0, 0, H + .02), mat('CL_Ceil', 0xf4f6f6, 0, .9), rt)
    wm = mat('CL_Wall', 0xe8eef0, 0, .6)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(.5, 1.5, 0, 2.15)]), ('w_front', (X0, Y0), (X1, Y0), [])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('door', (.05, .98, 2.1), (X1 - .02, -1.0, 1.05), mat('CL_Door', 0xd8dcd8, .1, .4), rt)
    sign('cl_door_sign', ['내과 3진료실'], .5, .14, (X1 - .07, -1.0, 2.3), (30, 80, 150), (255, 255, 255), rt, rot=(0, 0, -PI / 2), res=(400, 112), emit=0)
    # doctor desk with monitors
    box('desk', (1.6, .7, .74), (-1.4, 1.4, .37), mat('CL_Desk', 0xf4f4f2, 0, .35, coat=.4), rt)
    box('desk_top', (1.62, .72, .03), (-1.4, 1.4, .755), mat('CL_Top', 0x8a6a48, 0, .5, tex='wood_oak_col.jpg', coat=.3), rt)
    scans = []
    for k, x in enumerate((-1.75, -1.05)):
        mg = node(f'mon{k}', rt, (x, 1.6, .77), (0, 0, (.15, -.15)[k]))
        box(f'mon{k}_stand', (.18, .14, .02), (0, 0, .01), M_blackmatte(), mg); stick(f'mon{k}_neck', (0, .02, .02), (0, .02, .22), .02, M_blackmatte(), mg, 6)
        rbox(f'mon{k}_bez', (.56, .03, .36), (0, 0, .4), M_blackgloss(), mg, .01)
        if k == 0:
            plane_uv('mon0_scr', .53, .32, (0, -.016, .4), mat('CL_Chart', 0xffffff, 0, .3, tex=_tex('cl_chart.jpg', (560, 340), chart_fn), emit=0xffffff, emit_s=.9, emit_tex=True), mg)
        else:
            for q in range(3): scans.append(plane_uv(f'mon1_ct{q}', .53, .32, (0, -.016 - q * .0005, .4), mat(f'CL_CT{q}', 0xffffff, 0, .3, tex=_tex(f'cl_ct{q}.jpg', (560, 340), ct_fn(q)), emit=0xffffff, emit_s=.9, emit_tex=True), mg))
    rbox('keyboard', (.42, .14, .02), (-1.4, 1.25, .78), M_blackmatte(), rt, .005)
    rbox('mouse', (.06, .1, .03), (-1.0, 1.25, .785), M_blackmatte(), rt, .015)
    sign('cl_plate', ['내과 전문의  한 지 원'], .5, .1, (-1.4, 1.04, .82), (30, 80, 150), (255, 255, 255), rt, res=(500, 100), emit=0)
    box('cl_plate_st', (.5, .06, .02), (-1.4, 1.08, .77), M_blackgloss(), rt)
    # stethoscope on desk
    torus('steth_tube', .12, .007, (-.85, 1.45, .78), mat('CL_Steth', 0x1a1a1a, 0, .4), rt, 24, 6, arc=PI * 1.6)
    cyl('steth_head', .025, .012, (-.75, 1.36, .772), M_chrome(), rt, 16)
    exec_chair('doc_chair', rt, (-1.4, 1.95, 0), 0, 0x1a1410, 1.1)
    # patient chair and stool
    pc = node('patient_chair', rt, (-.6, .9, 0), (0, 0, PI / 2 + .3))
    rbox('pc_seat', (.46, .44, .06), (0, 0, .45), mat('CL_PChair', 0x3a7ab0, 0, .5), pc, .02)
    rbox('pc_back', (.44, .05, .4), (0, .21, .72), mat('CL_PChair', 0x3a7ab0, 0, .5), pc, .02)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pc_leg{sx}{sy}', (sx * .2, sy * .18, 0), (sx * .2, sy * .18, .44), .01, M_chrome(), pc, 6)
    cyl('stool_seat', .2, .06, (.1, 1.2, .5), mat('CL_Stool', 0x2a2a2c, 0, .5), rt, 20); cyl('stool_post', .03, .5, (.1, 1.2, 0), M_chrome(), rt, 10)
    # X-ray light box on the left wall
    box('xb_frame', (.06, 1.0, .75), (X0 + .07, .2, 1.65), mat('CL_XFrame', 0xd8dcde, .3, .4), rt)
    xr_off = plane_uv('xb_face', .9, .66, (X0 + .105, .2, 1.65), mat('CL_XOff', 0x8a9096, 0, .3), rt, rot=(0, 0, PI / 2))
    xr_on = plane_uv('xb_film', .9, .66, (X0 + .11, .2, 1.65), mat('CL_XFilm', 0xffffff, 0, .3, tex=_tex('cl_xray.jpg', (640, 480), xray_fn), emit=0xffffff, emit_s=1.6, emit_tex=True), rt, rot=(0, 0, PI / 2))
    # exam couch with paper roll and curtain
    couch = node('couch', rt, (1.4, .9, 0))
    box('couch_base', (1.9, .65, .55), (0, 0, .275), mat('CL_CouchB', 0xe8ecee, .1, .4), couch)
    rbox('couch_pad', (1.9, .65, .1), (0, 0, .6), mat('CL_CouchPad', 0x2a5a7a, 0, .5, coat=.3), couch, .03)
    rbox('couch_head', (.5, .65, .12), (-.75, 0, .7), mat('CL_CouchPad', 0x2a5a7a, 0, .5, coat=.3), couch, .03, rot=(0, -.3, 0))
    box('couch_paper', (1.6, .5, .005), (.1, 0, .655), mat('CL_Paper', 0xf8f8f4, 0, .8), couch)
    cyl('paper_roll', .06, .5, (-.98, -.25, .7), mat('CL_Paper', 0xf8f8f4, 0, .8), couch, 16, rot=(-PI / 2, 0, 0))
    box('step', (.5, .3, .2), (.2, -.5, .1), mat('CL_Step', 0xd8dcde, .3, .4), couch)
    stick('track_a', (.3, .4, H - .05), (X1 - .06, .4, H - .05), .012, M_satin(), rt, 6)
    cur = node('curtain', rt, (X1 - .1, .4, H - .1))
    box('curtain_p', (2.0, .02, 2.0), (-1.0, 0, -1.0), mat('CL_Curtain', 0x9ac8d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.7), cur)
    # BP monitor on wall, sink, sanitiser, poster
    box('bp_mon', (.25, .08, .3), (X0 + .55, Y1 - .1, 1.5), mat('CL_BP', 0xf0f2f4, .1, .4), rt)
    box('bp_scr', (.16, .01, .1), (X0 + .55, Y1 - .145, 1.56), glow('CL_BPScr', 0x80ffa0, 2.5), rt)
    torus('bp_cuff', .08, .02, (X0 + .55, Y1 - .15, 1.25), mat('CL_Cuff', 0x2a3a6a, 0, .6), rt, 16, 6, rot=(PI / 2, 0, 0))
    box('sink_cab', (.6, .45, .85), (1.9, Y1 - .25, .425), mat('CL_Desk', 0xf4f4f2, 0, .35, coat=.4), rt)
    box('sink', (.45, .35, .12), (1.9, Y1 - .25, .8), mat('CL_SinkIn', 0xeef0f0, 0, .15, coat=.8), rt)
    stick('sink_tap', (1.9, Y1 - .07, .86), (1.9, Y1 - .18, 1.05), .012, M_chrome(), rt, 6)
    rbox('sanitiser', (.08, .08, .18), (2.25, Y1 - .2, .94), mat('CL_San', 0xeef4f8, 0, .1, alpha=.7), rt, .02)
    sign('cl_poster', ['손 씻기 6단계', '손바닥 · 손등 · 손가락 사이', '두 손 모아 · 엄지 · 손톱 밑'], .6, .8, (.5, Y1 - .07, 1.6), (250, 252, 255), (30, 80, 150), rt, res=(450, 600), fs=30, emit=0)
    lights = node('lights', rt)
    for x in (-1.2, 1.2): box(f'cl{x}', (1.2, .6, .03), (x, 0, H - .03), glow('CL_Panel', 0xf8fcff, 9), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    xr_on.scale = OFF
    clip(xr_on, 'xray', 'scale', [(0, OFF), (.5, OFF), (.55, (1, 1, 1)), (.6, OFF), (.7, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(cur, 'curtain', 'scale', [(0, (.12, 1, 1)), (.4, (.12, 1, 1)), (2.0, (1, 1, 1)), (D_, (1, 1, 1))])
    cur.scale = (.12, 1, 1)
    for k, sc in enumerate(scans):
        keys = [(0, (1, 1, 1) if k == 0 else OFF)]
        for q in range(3):
            on = q == k; t0 = q * 1.3
            keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
        keys.append((D_, (1, 1, 1) if k == 0 else OFF2)); clip(sc, 'scan', 'scale', keys)
        if k: sc.scale = OFF
    return rt

def sono_fn(k):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(0, 0, 0)); r = random.Random(10 + k)
        cx, cy = W / 2, 40
        d.pieslice([cx - 420, cy - 420, cx + 420, cy + 420], 50, 130, fill=(40, 40, 40))
        for _ in range(9000):  # speckle inside the fan
            a = math.radians(r.uniform(52, 128)); rr_ = r.uniform(30, 410); x = cx + math.cos(a) * rr_; y = cy + math.sin(a) * rr_
            g = r.randint(40, 150); d.point((x, y), fill=(g, g, g))
        sx, sy = cx + (k - 1) * 18, cy + 250
        d.ellipse([sx - 120, sy - 80, sx + 120, sy + 80], fill=(6, 6, 6))  # gestational sac
        d.ellipse([sx - 50, sy - 30, sx + 10, sy + 30], fill=(190, 190, 190)); d.ellipse([sx + 5, sy - 18, sx + 60, sy + 22], fill=(170, 170, 170))
        d.text((16, 14), 'KURO 여성병원  GA 9w%dd' % (2 + k), font=ImageFont.truetype(FK, 20), fill=(220, 220, 220))
        d.text((16, H_ - 34), 'FHR 162 bpm', font=ImageFont.truetype(FK, 20), fill=(120, 255, 140))
    return fn

def ultrasound(rt):
    X0, X1, Y0, Y1, H = -2.5, 2.5, -2.25, 2.25, 2.7
    uv_box(box('floor', (5, 4.5, .04), (0, 0, -.02), mat('US_Floor', 0xffffff, 0, .4, tex='wood_oak_col.jpg', coat=.3), rt), 1.4)
    box('ceiling', (5, 4.5, .04), (0, 0, H + .02), mat('US_Ceil', 0xece8e4, 0, .9), rt)
    wm = mat('US_Wall', 0xe8dcd4, 0, .7)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.4, 1.4, 0, 2.15)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('door', (.98, .05, 2.1), (X0 + .9, Y0 + .02, 1.05), mat('US_Door', 0xd8ccc0, 0, .5), rt)
    # exam bed along the back wall
    bed = node('bed', rt, (.2, 1.4, 0))
    box('bed_base', (1.9, .7, .55), (0, 0, .275), mat('US_BedB', 0xeae6e0, .1, .4), bed)
    rbox('bed_pad', (1.9, .7, .1), (0, 0, .6), mat('US_Pad', 0xd8b8b0, 0, .5, coat=.3), bed, .03)
    rbox('bed_back', (.6, .7, .1), (-.72, 0, .78), mat('US_Pad', 0xd8b8b0, 0, .5, coat=.3), bed, .03, rot=(0, -.55, 0))
    rbox('bed_pillow', (.35, .5, .1), (-.78, 0, .9), mat('US_Pillow', 0xf4f0ec, 0, .8), bed, .04, rot=(0, -.55, 0))
    rbox('bed_blanket', (.9, .66, .05), (.45, 0, .67), mat('US_Blanket', 0xa8c0d8, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.6), bed, .02)
    rbox('bed_towel', (.4, .5, .02), (-.05, 0, .66), mat('US_Towel', 0xf8f8f4, 0, .9), bed, .01)
    # ultrasound cart
    cart = node('us_cart', rt, (1.55, .55, 0), (0, 0, -.6))
    for sx in (-1, 1):
        for sy in (-1, 1): sphere(f'cart_w{sx}{sy}', .04, (sx * .22, sy * .25, .04), M_blackmatte(), cart, 10, 8)
    box('cart_base', (.55, .62, .1), (0, 0, .12), mat('US_Cart', 0xf0f0f2, .1, .35), cart)
    stick('cart_post', (0, .1, .17), (0, .1, .8), .05, mat('US_Cart', 0xf0f0f2, .1, .35), cart, 12)
    rbox('cart_console', (.6, .45, .12), (0, -.02, .86), mat('US_Cart', 0xf0f0f2, .1, .35), cart, .03, rot=(.25, 0, 0))
    box('cart_keys', (.4, .2, .01), (0, -.1, .93), mat('US_Keys', 0x3a3a3e, .2, .5), cart, rot=(.25, 0, 0))
    sphere('cart_ball', .03, (.15, -.15, .94), mat('US_Ball', 0x40a0e0, 0, .2, coat=.8), cart, 12, 8)
    stick('cart_arm', (0, .12, .92), (0, .12, 1.3), .02, M_satin(), cart, 8)
    rbox('cart_mon', (.55, .04, .38), (0, .08, 1.45), M_blackgloss(), cart, .01, rot=(-.1, 0, 0))
    frames = []
    for k in range(3):
        frames.append(plane_uv(f'sono{k}', .5, .34, (0, .055 - k * .0005, 1.45), mat(f'US_Sono{k}', 0xffffff, 0, .3, tex=_tex(f'us_sono{k}.jpg', (720, 480), sono_fn(k)), emit=0xffffff, emit_s=1.3, emit_tex=True), cart, rot=(-.1, 0, 0)))
    heart = node('heart_marker', cart, (.18, .055 - .002, 1.33))
    sphere('heart_dot', .012, (0, 0, 0), glow('US_Heart', 0x40ff60, 30), heart, 8, 6)
    for k in range(2): stick(f'holder{k}', (.25, -.18 + k * .06, .9), (.3, -.2 + k * .06, .95), .015, M_satin(), cart, 6)
    probe = node('probe', rt, (.45, 1.1, .7))
    rbox('probe_body', (.05, .03, .14), (0, 0, .07), mat('US_Probe', 0xf0f0f2, 0, .3, coat=.5), probe, .012)
    rbox('probe_head', (.06, .035, .03), (0, 0, 0), mat('US_ProbeH', 0x3a3a3e, 0, .4), probe, .01)
    for i in range(6): stick(f'probe_cable{i}', (.45 + i * .17, 1.1 - i * .09, .9 - i * .02), (.45 + (i + 1) * .17, 1.1 - (i + 1) * .09, .9 - (i + 1) * .02), .006, mat('US_Cable', 0xd8d8dc, 0, .5), rt, 4)
    cyl('gel', .03, .16, (1.75, .35, .93), mat('US_Gel', 0x60b0f0, 0, .1, coat=.8, alpha=.85), rt, 12)
    # wall screen for the patient and partner chair
    box('wall_tv', (.03, 1.0, .58), (X1 - .08, 1.3, 1.75), M_blackgloss(), rt)
    tvs = []
    for k in range(3):
        tvs.append(plane_uv(f'tv_sono{k}', .96, .54, (X1 - .1 - k * .0005, 1.3, 1.75), mat(f'US_Sono{k}', 0xffffff, 0, .3), rt, rot=(0, 0, -PI / 2)))
    pc = node('partner_chair', rt, (-1.2, .3, 0), (0, 0, PI - .5))
    rbox('pt_seat', (.48, .46, .08), (0, 0, .45), mat('US_Chair', 0x8a6a50, 0, .6, ntex='fabric_gray_nrm.jpg', nstr=.5), pc, .03)
    rbox('pt_back', (.46, .06, .45), (0, .21, .74), mat('US_Chair', 0x8a6a50, 0, .6), pc, .03)
    for sx in (-1, 1):
        for sy in (-1, 1): stick(f'pt_leg{sx}{sy}', (sx * .2, sy * .18, 0), (sx * .2, sy * .18, .42), .012, M_walnut(), pc, 6)
    rbox('tissue', (.24, .12, .09), (-.9, 1.4, .64), mat('US_Tissue', 0xf0d8e0, 0, .5), rt, .02)
    stick('track', (X0 + .3, 0, H - .05), (X1 - .3, 0, H - .05), .012, M_satin(), rt, 6)
    box('curtain_open', (.3, .04, 2.0), (X0 + .5, 0, H - 1.1), mat('US_Curtain', 0xc8a8b0, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=.8), rt)
    print_ = node('sono_print', cart, (.2, -.24, .84))
    box('print_paper', (.1, .002, .08), (0, 0, 0), mat('US_Print', 0xffffff, 0, .4, tex='us_sono1.jpg'), print_, rot=(-PI / 2 + .25, 0, 0))
    lights = node('lights', rt)
    box('cove', (4.6, .05, .03), (0, Y1 - .1, H - .1), glow('US_Cove', 0xffc890, 6), lights)
    cyl('down', .1, .02, (-1.2, -.8, H - .02), glow('US_Down', 0xffe0c0, 6), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for group in (frames, tvs):
        for k, sc in enumerate(group):
            keys = [(0, (1, 1, 1) if k == 0 else OFF)]
            for q in range(3):
                on = q == k; t0 = q * 1.3
                keys += [(t0 + .02, (1, 1, 1) if on else OFF), (t0 + 1.28, (1, 1, 1) if on else OFF)]
            keys.append((D_, (1, 1, 1) if k == 0 else OFF2)); clip(sc, 'scan', 'scale', keys)
            if k: sc.scale = OFF
    clip(probe, 'scan', 'location', [(0, (.45, 1.1, .7)), (1.0, (.65, 1.25, .7)), (2.0, (.45, 1.35, .71)), (3.0, (.6, 1.15, .7)), (D_, (.45, 1.1, .7))])
    clip(probe, 'scan', 'rotation_euler', [(0, (0, .3, 0)), (1.0, (.2, .1, 0)), (2.0, (-.15, .35, 0)), (3.0, (.1, .2, 0)), (D_, (0, .3, 0))])
    clip(heart, 'heartbeat', 'scale', [(i * .1, (1.8, 1.8, 1.8) if i % 4 == 0 else (1, 1, 1)) for i in range(41)])
    clip(print_, 'print', 'location', [(0, (.2, -.24, .84)), (.4, (.2, -.24, .84)), (1.8, (.2, -.36, .8)), (D_, (.2, -.36, .8))])
    return rt

for f in (clinic_room, ultrasound): f.keep_origin = True
ASSETS = {'ka_set_clinic_room': clinic_room, 'ka_set_ultrasound': ultrasound}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
