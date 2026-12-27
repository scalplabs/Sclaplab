"""HQ people v2 for the elevator comedy shorts: suit, ajeossi, grandma, security_guard, rider, kid_boy, science_teacher.
Same KURO skeleton and clip names as v1 (plus sprint, run_stop, button_mash, panic_look, shrug, blink, eyes_closed),
built with the realism pass first used on the bike mechanic (src/hq_realism.py, src/a_human_hq23.py):
garments that hang from the chest and seat with seams and drape folds, woven fabric maps, face colour placed from the
real landmarks of each head, strand eyebrows, baked skin colour / roughness maps, crossed-arm hand wrap.
Per person: distinct face and body morphs (MakeHuman CC0 targets), age wrinkles for the older ones, moustache and
belly (ajeossi), white permed hair (grandma), open-face helmet that clears the eyes (rider), a tie that lies on the
shirt and follows the torso (suit, guard, teacher).  The v1 files are left untouched; these export as *_v2.
run: python3 a_human_hq_v2.py [name ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy
import numpy as np
import bpy
import a_human_hq3 as H3
import a_human_hq23 as Q
import human_parts2 as P2
import hq_realism as HR
import mhbase
from kit import build

import a_human_hq4 as H4, a_human_hq5 as H5, a_human_hq10 as H10, a_human_hq15 as H15
SRC = {'suit': H4.VARIANTS['ka_human_hq_suit'], 'ajeossi': H4.VARIANTS['ka_human_hq_ajeossi'], 'grandma': H4.VARIANTS['ka_human_hq_grandma'],
       'rider': H4.VARIANTS['ka_human_hq_rider'], 'kid_boy': H5.VARIANTS['ka_human_hq_kid_boy'],
       'security_guard': H10.VARIANTS['ka_human_hq_security_guard'], 'science_teacher': H15.VARIANTS['ka_human_hq_science_teacher']}
LIP = {'face_mouth_mouth-lowerlip-volume-incr': .12}
def M(base, **f):
    d = dict(base or mhbase.MIX); d.update(LIP); d.update(f); return d

EXTRA = {   # cfg overrides, face/body morphs, and realism options per person
    'suit': dict(cfg=dict(height=1.79, hair_col=0x1c1814, cap_col=0x120e0b),
                 mix=dict(base={'macrodetails_asian-male-young': .8, 'macrodetails_caucasian-male-young': .2,
                                'macrodetails_proportions_male-young-averagemuscle-averageweight-idealproportions': .7,
                                'macrodetails_universal-male-young-averagemuscle-minweight': .3},
                          **{'face_head_head-oval': .6, 'face_chin_chin-prominent-incr': .35, 'face_nose_nose-hump-incr': .35, 'face_nose_nose-scale-vert-incr': .25,
                             'face_nose_nose-scale-horiz-decr': .2, 'face_cheek_l-cheek-bones-incr': .35, 'face_cheek_r-cheek-bones-incr': .35,
                             'face_head_head-fat-decr': .4, 'face_eyes_l-eye-height2-incr': .2, 'face_eyes_r-eye-height2-incr': .2}),
                 age=.1, beard=.22, tie=True, brow=dict(color=0x17110c, n=270)),
    'ajeossi': dict(cfg=dict(height=1.68),
                    mix=dict(base={'macrodetails_asian-male-young': .3, 'macrodetails_asian-male-old': .5, 'macrodetails_caucasian-male-old': .2,
                                   'macrodetails_proportions_male-old-averagemuscle-averageweight-idealproportions': .3,
                                   'macrodetails_universal-male-old-averagemuscle-maxweight': .9, 'macrodetails_universal-male-young-averagemuscle-maxweight': .7},
                             **{'face_head_head-square': .45, 'face_head_head-fat-incr': .7, 'face_chin_chin-width-incr': .45, 'face_nose_nose-scale-horiz-incr': .5,
                                'face_nose_nose-point-width-incr': .5, 'face_eyes_l-eye-scale-decr': .35, 'face_eyes_r-eye-scale-decr': .35,
                                'face_eyebrows_eyebrows-trans-down': .2, 'face_mouth_mouth-scale-horiz-incr': .2}),
                    age=.6, beard=.34, moustache=True, belly=.075, brow=dict(color=0x1e1915, n=340, lift=.0132)),
    'grandma': dict(cfg=dict(height=1.54),
                    mix=dict(base={'macrodetails_asian-female-old': .85, 'macrodetails_caucasian-female-old': .15,
                                   'macrodetails_proportions_female-old-averagemuscle-averageweight-idealproportions': .4,
                                   'macrodetails_universal-female-old-averagemuscle-maxweight': .35},
                             **{'face_head_head-round': .3, 'face_head_head-fat-incr': .2, 'face_eyes_l-eye-scale-decr': .2, 'face_eyes_r-eye-scale-decr': .2, 'face_mouth_mouth-lowerlip-volume-incr': -.25}),
                    age=1.0, beard=0.0, perm=True, belly=.03, brow=dict(color=0x8a8580, n=170, lift=.0138)),
    'security_guard': dict(cfg=dict(height=1.71, hair_col=0x55504a, cap_col=0x3a3632),
                           mix=dict(base=None, **{'face_head_head-square': .75, 'face_head_head-fat-incr': .5, 'face_chin_chin-width-incr': .35,
                                                  'face_nose_nose-scale-horiz-incr': .4, 'face_eyes_l-eye-scale-decr': .3, 'face_eyes_r-eye-scale-decr': .3,
                                                  'face_cheek_l-cheek-bones-incr': .3, 'face_cheek_r-cheek-bones-incr': .3,
                                                  'macrodetails_universal-male-old-averagemuscle-maxweight': .45}),
                           col={'HQ_Sweat': (.012, .022, .07), 'HQ_Chino': (.012, .022, .07), 'HQ_Shirt': (.5, .6, .75)},
                           age=.35, beard=.3, tie=True, brow=dict(color=0x1e1a16, n=300, lift=.014)),
    'rider': dict(cfg=dict(),
                  mix=dict(base={'macrodetails_asian-male-young': .85, 'macrodetails_caucasian-male-young': .15,
                                 'macrodetails_proportions_male-young-averagemuscle-averageweight-idealproportions': .5},
                           **{'face_head_head-triangular': .3, 'face_eyes_l-eye-scale-incr': .25, 'face_eyes_r-eye-scale-incr': .25,
                              'face_nose_nose-point-width-incr': .3, 'face_chin_chin-width-decr': .25}),
                  age=0, beard=.16, helmet=True, brow=dict(color=0x1a130e, n=250)),
    'kid_boy': dict(cfg=dict(), mix=dict(base=None, **{'face_head_head-round': .3}), age=0, beard=0, brow=dict(color=0x2a2018, n=200, lift=.0135)),
    'science_teacher': dict(cfg=dict(),
                            mix=dict(base=None, **{'face_nose_nose-hump-incr': .3, 'face_eyebrows_eyebrows-trans-up': .2, 'face_head_head-fat-decr': .2}),
                            age=.4, beard=.26, tie=True, brow=dict(color=0x18120d, n=280)),
}
# pass 2 (after the coordinator's photo check): bone structure, hair cut, brows, neckline, collars, glasses, uniform
CREW = dict(neck_r=.1, neck_dip=.02)
PASS2 = {
    'suit': dict(cfg=dict(clean_hem=True, skin=1.03),
                 sculpt=dict(lip_back=.0022, lip_thin=.26, mouth_w=-.04, jaw=-.004, cheek_hollow=.0025, chin=.003, nose_len=.002, nose_bridge=.0022),
                 hair=dict(style='side'), brow=dict(arch_h=.0014, thick=.85), collar=True),
    'ajeossi': dict(rib=True, cfg=dict(CREW, skin=.95),
                    sculpt=dict(lip_back=.0016, lip_thin=.2, mouth_w=.05, jaw=.007, cheek=.004, chin=-.001, nose_len=-.001),
                    hair=dict(style='short', length=.85, recede=.014), brow=dict(arch_h=.0007, thick=1.25, tilt=-.0015)),
    'grandma': dict(rib=True, cfg=dict(CREW, skin=.97),
                    sculpt=dict(lip_back=.0022, lip_thin=.38, mouth_w=-.07, cheek=-.002, cheek_hollow=.0025, chin=-.002, nose_len=.0025),
                    brow=dict(arch_h=.0022, thick=.75)),
    'security_guard': dict(cfg=dict(outfit='casual', tie=False, buttons=True, neck_r=.072, neck_dip=.012, skin=.92, dress_shoes=True,
                                    col={'HQ_Sweat': (.2, .32, .58), 'HQ_Chino': (.012, .02, .055), 'HQ_Tie': (.012, .02, .06)}),
                           sculpt=dict(lip_back=.0018, lip_thin=.22, mouth_w=.03, jaw=.009, cheek=.003, chin=.002, nose_len=-.0015),
                           hair=dict(style='buzz'), brow=dict(arch_h=.0006, thick=1.2, tilt=-.001), collar=True, tie_on='sweatshirt', guard=True),
    'rider': dict(rib=True, cfg=dict(CREW, skin=.9),
                  sculpt=dict(lip_back=.0016, lip_thin=.2, mouth_w=.02, jaw=-.004, cheek_hollow=.003, chin=-.002, nose_bridge=-.0012),
                  hair=dict(style='short', length=.6), beard=.34, brow=dict(arch_h=.0018, thick=1.1, tilt=.0012)),
    'kid_boy': dict(rib=True, cfg=dict(CREW, skin=1.05),
                    sculpt=dict(lip_back=.0012, lip_thin=.14, cheek=.004, jaw=-.002, nose_len=-.002),
                    hair=dict(style='bowl'), brow=dict(arch_h=.0016, thick=.75)),
    'science_teacher': dict(cfg=dict(clean_hem=True, skin=.99, hair_col=0x4a4642, cap_col=0x3a3734),
                            sculpt=dict(lip_back=.0022, lip_thin=.3, mouth_w=-.03, jaw=-.002, cheek_hollow=.003, chin=.002, nose_len=.003, nose_bridge=.003),
                            hair=dict(style='swept', recede=.022, length=.9), brow=dict(arch_h=.0024, thick=.95), collar=True, glasses=True),
}

FABRIC_SUIT = {'HQ_Sweat': ('fabric_twill', 9.0, 1.0), 'HQ_Chino': ('fabric_twill', 9.0, 1.0), 'HQ_Shirt': ('fabric_canvas', 12.0, .5)}

BELLY = [0.0]
_orig_morphed = mhbase.morphed
def belly_morphed(mix=mhbase.MIX, height=1.78):
    """MakeHuman body plus a rounded belly (pushed forward and a little down, softly blended into the sides)"""
    B, UV, G, s = _orig_morphed(mix, height)
    A = BELLY[0]
    if A > 0:
        body = np.unique(np.concatenate([np.array(f) for f, _ in G['body']]))
        H = B[body, 2].max(); zc = .585 * H
        reg = body[(np.abs(B[body, 2] - zc) < .08 * H) & (np.abs(B[body, 0]) < .16)]
        yf = B[reg, 1].min(); yb = B[reg, 1].max(); ym = (yf + yb) / 2
        x, y, z = B[:, 0], B[:, 1], B[:, 2]
        gz = np.exp(-((z - zc) / (.075 * H)) ** 2); gx = np.exp(-(x / .13) ** 2)
        front = np.clip((ym - y) / (ym - yf), 0, 1) ** 1.5
        B[:, 1] -= A * gz * gx * front
        B[:, 2] -= .25 * A * gz * gx * front * np.clip((zc - z) / (.08 * H) + .5, 0, 1)
        side = np.clip(1 - np.abs(y - ym) / (yb - ym + 1e-6), 0, 1)
        B[:, 0] += np.sign(x) * .25 * A * gz * np.exp(-((np.abs(x) - .14) / .05) ** 2) * side
    return B, UV, G, s

def cfg_for(key):
    c = copy.deepcopy(SRC[key]); e = EXTRA[key]
    c.update(copy.deepcopy(e['cfg']))
    if e.get('col'): c['col'] = dict(c['col'], **e['col'])
    p2 = copy.deepcopy(PASS2[key]['cfg']); pc = p2.pop('col', None); c.update(p2)
    if pc: c['col'] = dict(c['col'], **pc)
    base = e['mix'].get('base') or c.get('mix')
    c['mix'] = M(base, **{k: v for k, v in e['mix'].items() if k != 'base'})
    c['brows'] = 1
    return c

def make(key):
    def fn(rt):
        e = EXTRA[key]
        H3.CFG.clear(); H3.CFG.update(copy.deepcopy(Q.BASE)); H3.CFG.update(cfg_for(key))
        if H3.CFG.get('gray'): H3.CFG['card_tex'] = H4.gray_textures(); H3.CFG['cap_tex'] = 'hq_hair_streak_gray.jpg'
        p = PASS2[key]
        Q.SAVED.clear(); Q.HAIR_OPTS.clear(); Q.HAIR_OPTS.update(brow=dict(e.get('brow', {}), **p.get('brow', {})), moustache=e.get('moustache', False), **p.get('hair', {}))
        Q.hooks_on(); BELLY[0] = e.get('belly', 0)
        H3.MH.morphed = belly_morphed
        try: H3.human_hq3(rt)
        finally: Q.hooks_off(); H3.MH.morphed = _orig_morphed
        body = Q.body_of(); arm = HR.find_arm()
        HR.face_sculpt(body, **p.get('sculpt', {}))
        L, rough = HR.face_tone(body, skin=H3.CFG['skin'], age=e.get('age', 0), beard=p.get('beard', e.get('beard', .2)), crease=p.get('crease', 'soft'))
        if e.get('perm'):
            hc = bpy.data.objects.get('hair_cards')
            if hc: bpy.data.objects.remove(hc)
            cap = bpy.data.objects.get('hair_cap')
            if cap: HR.perm_hair(rt, arm, cap)
        if e.get('helmet'): HR.jet_helmet(rt, body, arm)
        jk = bpy.data.objects.get('sweatshirt'); ds = bpy.data.objects.get('dress_shirt'); pants = bpy.data.objects.get('chinos')
        suit = H3.CFG.get('outfit') == 'suit'
        reg = fold_regions(arm, .25 if suit else .7)
        if jk is not None: HR.fold_pass(jk, .0016 if suit else .0022, seed=3, regions=reg, freq=(22, 40))
        if pants is not None: HR.fold_pass(pants, .0016, seed=5, regions=reg, freq=(22, 40))
        if jk is not None and not suit and p.get('collar'): print('NECKFLAPS', HR.trim_neck_flaps(jk))
        under = ds if ds is not None else jk
        if p.get('collar') and under is not None:
            colr = HR.shirt_collar(rt, under, tuple(H3.CFG['col'].get('HQ_Shirt' if ds is not None else 'HQ_Sweat', (.9, .9, .9))), body=(Q.SAVED.get('full') or body) if ds is None else None)
            if colr is not None: HR.skin_from([colr], [under])
        if (e.get('tie') or p.get('tie_on')) and under is not None:
            tie = HR.rebuild_tie(rt, under, arm, tuple(H3.CFG['col'].get('HQ_Tie', (.02, .03, .08))), z_tip=1.0 if ds is None else 1.06)
            HR.skin_from([tie], [under])
            if jk is not None and ds is not None: clear_tie(jk, tie)
        tl = bpy.data.objects.get('jacket_tail')
        if tl is not None and jk is not None:
            hem = H3.CFG.get('hem') or .925; jcol = tuple(H3.CFG['col'].get('HQ_Sweat', (.5, .5, .5)))
            coat = bool(H3.CFG.get('coat'))
            sk = HR.jacket_skirt(rt, jk, tl, hem, jcol, cutaway=0.0 if coat else .4, z_cut=hem - .035, coat=coat)
            HR.remove_objects('button')
            lp = HR.lapels(rt, jk, jcol); HR.skin_from(lp, [jk])
            fe = HR.front_edge(rt, [jk, sk], jcol, z_top=1.125, z_bot=(hem - .035) if not coat else float(HR.verts(sk)[:, 2].min()) + .01)
            if fe is not None: HR.skin_from([fe], [jk, sk])
            bz = [1.18, 1.06, .94, .82, .70] if coat else [1.0, .905]
            bt = HR.place_buttons(rt, [jk, sk], bz, col=0xe8e6e0 if coat else 0x1a1714)
            pk = []
            dark = P2.use_vcol(HR.mat('HQ_PocketFlap', 0xffffff, 0, .7, ntex='hq23_fabric_twill_nrm.jpg', nstr=.4))
            welt = HR.mat('HQ_PocketWelt', 0x0a0908, 0, .8)
            if coat:
                for sg in (1, -1): pk.append(HR.surface_patch(rt, [HR.bvh_of(sk)], f'coat_pocket{sg}', (sg * .11, -.3, .79), (.15, .17), (0, -1, 0), dark, .0015, .0012, (8, 8)))
                pk.append(HR.surface_patch(rt, [HR.bvh_of(jk)], 'coat_breast_pocket', (.09, -.3, 1.26), (.1, .12), (0, -1, 0), dark, .0015, .0012, (6, 6)))
            else:
                for sg in (1, -1):
                    pk.append(HR.surface_patch(rt, [HR.bvh_of(sk)], f'hip_welt{sg}', (sg * .112, -.3, .892), (.132, .004), (0, -1, 0), welt, .0006, .0003, (8, 1)))
                    pk.append(HR.surface_patch(rt, [HR.bvh_of(sk)], f'hip_flap{sg}', (sg * .112, -.3, .87), (.13, .042), (0, -1, 0), dark, .0026, .0008, (10, 4)))
                pk.append(HR.surface_patch(rt, [HR.bvh_of(jk)], 'breast_welt', (.09, -.3, 1.3), (.095, .014), (0, -1, 0), dark, .0022, .0008, (8, 2)))
            for o in pk: HR.stitch_vcol(o, jcol)
            HR.skin_from(pk + bt, [jk, sk])
        if p.get('rib') and jk is not None:
            rb = HR.rib_collar(rt, jk, tuple(H3.CFG['col'].get('HQ_Sweat', (.5, .5, .5))))
            if rb is not None: HR.skin_from([rb], [jk])
        if p.get('guard') and jk is not None: guard_kit(rt, jk, body, arm)
        if p.get('glasses'): HR.glasses(rt, body, arm)
        old = dict(Q.FABRIC); old_n = Q._neutral
        if H3.CFG.get('outfit') == 'suit': Q.FABRIC.update(FABRIC_SUIT)
        Q.FABRIC.update({'HQ_Collar': ('fabric_canvas', 12.0, .5), 'HQ_Uniform': ('fabric_twill', 9.0, .8)})
        Q._neutral = lambda kind: (old_n(kind), HR.heather_textures(kind))[1]
        try: Q.fabric_pass()
        finally: Q.FABRIC.clear(); Q.FABRIC.update(old); Q._neutral = old_n
        Q.skin_pass()
        HR.skin_maps(body, rough, f'hqv2_{key}')
        for a in list(body.data.color_attributes): body.data.color_attributes.remove(a)
        bpy.data.objects.remove(Q.SAVED['full'])
    fn.keep_origin = False
    return fn

def fold_regions(arm, waist=.7):
    """big folds only where cloth bunches: elbow crooks, armpits, waist; elsewhere a quarter strength"""
    mw = arm.matrix_world; pts = []
    for b in ('forearm.L', 'forearm.R'):
        if b in arm.data.bones: pts.append((np.array(mw @ arm.data.bones[b].head_local), .07))
    for b in ('upper_arm.L', 'upper_arm.R'):
        if b in arm.data.bones: pts.append((np.array(mw @ arm.data.bones[b].head_local) + np.array([0, 0, -.06]), .08))
    def f(P):
        w = .22 + np.zeros(len(P))
        for c, r in pts: w += np.exp(-np.sum((P - c) ** 2, 1) / r ** 2)
        w += waist * np.exp(-((P[:, 2] - 1.0) / .05) ** 2)
        return np.clip(w, 0, 1.2)
    return f

def guard_kit(rt, shirt, body, arm):
    """uniform details (fictional, no real agency marks): shoulder epaulettes with a button, two flap chest pockets,
    a name tag over the right pocket and a plain shield badge on the left; skinned from the shirt"""
    from kit import sphere
    bv = [HR.bvh_of(shirt)]; P = HR.verts(shirt)
    navy = HR.mat('HQ_Uniform', 0x141c30, 0, .75, ntex='hq23_fabric_twill_nrm.jpg', nstr=.6)
    flapm = HR.mat('HQ_UniformFlap', 0x6a86b8, 0, .8, ntex='hq23_fabric_canvas_nrm.jpg', nstr=.5)
    tagm = HR.mat('HQ_NameTag', 0xf2f0ea, 0, .35, coat=.4); stripe = HR.mat('HQ_NameTagBar', 0x1a2440, 0, .4)
    gold = HR.mat('HQ_UniformBrass', 0xc8a050, 1, .3)
    out = []
    for sg in (1, -1):
        sel = (np.abs(P[:, 0] - sg * .135) < .01) & (P[:, 2] > 1.35) & (P[:, 2] < 1.49) & (np.abs(P[:, 1] - np.median(P[:, 1])) < .06)
        if sel.sum() == 0: continue
        top = P[sel][np.argmax(P[sel][:, 2])]
        out.append(HR.surface_patch(rt, bv, f'epaulette{sg}', (sg * .135, top[1], top[2]), (.046, .085), (0, 0, 1), navy, .0025, .0009, (4, 10), up=(1, 0, 0)))
        sel2 = (np.abs(P[:, 0] - sg * .1) < .006) & (P[:, 2] > 1.3) & (P[:, 2] < 1.5) & (np.abs(P[:, 1] - np.median(P[:, 1])) < .06)
        bt = P[sel2][np.argmax(P[sel2][:, 2])] if sel2.sum() else top
        out.append(sphere(f'epaulette_btn{sg}', .0055, (sg * .1, bt[1], bt[2] + .0045), gold, rt, 10, 8))
        out.append(HR.surface_patch(rt, bv, f'chest_pocket{sg}', (sg * .088, -.3, 1.282), (.086, .096), (0, -1, 0), flapm, .0015, .0012, (8, 8)))
        out.append(HR.surface_patch(rt, bv, f'pocket_flap{sg}', (sg * .088, -.3, 1.338), (.092, .032), (0, -1, 0), navy, .002, .004, (8, 3)))
        out.append(HR.surface_patch(rt, bv, f'pocket_btn_tab{sg}', (sg * .088, -.3, 1.328), (.011, .011), (0, -1, 0), gold, .002, .0065, (2, 2)))
    out.append(HR.surface_patch(rt, bv, 'name_tag', (-.088, -.3, 1.376), (.072, .019), (0, -1, 0), tagm, .0018, .0012, (6, 2)))
    out.append(HR.surface_patch(rt, bv, 'name_tag_bar', (-.088, -.3, 1.382), (.072, .005), (0, -1, 0), stripe, .0012, .0032, (6, 1)))
    out.append(HR.surface_patch(rt, bv, 'chest_badge', (.088, -.3, 1.385), (.03, .034), (0, -1, 0), gold, .0018, .0012, (4, 4)))
    HR.skin_from(out, [shirt])
    return out

def clear_tie(jacket, tie):
    """the buttoned jacket front must stay in front of the tie (so the tip never shows through when running)"""
    Pj = HR.verts(jacket); Pt = HR.verts(tie)
    zs = np.arange(.95, 1.25, .01); ty = []
    for zz in zs:
        k = np.abs(Pt[:, 2] - zz) < .006
        ty.append(Pt[k, 1].min() if k.sum() else np.nan)
    ty = np.array(ty); ok = ~np.isnan(ty)
    if ok.sum() < 3: return
    ty = np.interp(Pj[:, 2], zs[ok], ty[ok])
    w = HR.sm(.08, .03, np.abs(Pj[:, 0])) * (Pj[:, 2] > .95) * (Pj[:, 2] < 1.25) * (Pj[:, 1] < 0)
    need = np.clip(Pj[:, 1] - (ty - .005), 0, None)
    D = np.zeros_like(Pj); D[:, 1] = -need * w
    D = HR.laplace(D, HR.edges(jacket), np.ones(len(Pj)), 12)
    HR.set_verts(jacket, Pj + D)

PASS3 = {   # eyes (size target, outer-corner tilt, double-lid fold) and brow thickness / spacing per person
    'suit': dict(mix={'face_eyes_l-eye-scale-decr': .12, 'face_eyes_r-eye-scale-decr': .12}, sculpt=dict(eye_tilt=.0014, eye_w=.0006), crease='mono',
                 brow=dict(thick=.75, inner=.0122, span=.049, arch_h=.0016)),
    'ajeossi': dict(sculpt=dict(eye_tilt=-.0014), crease='mono', brow=dict(thick=1.45, inner=.0102, span=.053, arch_h=.0006, tail_drop=.003)),
    'grandma': dict(sculpt=dict(eye_tilt=-.0018, lid_fold=.0006), crease='double', brow=dict(thick=.65, inner=.0128, span=.046, arch_h=.0022)),
    'security_guard': dict(cfg=dict(neck_r=.1, neck_dip=.02), sculpt=dict(eye_tilt=-.0004), crease='mono',
                           brow=dict(thick=1.3, inner=.0098, span=.052, arch_h=.0005, tilt=-.0008)),
    'rider': dict(mix={'face_eyes_l-eye-scale-incr': .1, 'face_eyes_r-eye-scale-incr': .1}, sculpt=dict(eye_tilt=.002, lid_fold=.0007), crease='double',
                  brow=dict(thick=1.15, inner=.0125, span=.052, arch_h=.002, tilt=.001)),
    'kid_boy': dict(mix={'face_eyes_l-eye-scale-incr': .35, 'face_eyes_r-eye-scale-incr': .35}, sculpt=dict(lid_fold=.0006), crease='double',
                    brow=dict(thick=.7, inner=.0128, span=.047, arch_h=.0008, tail_drop=.0008, lift=.0152)),
    'science_teacher': dict(mix={'face_eyes_l-eye-height2-incr': .3, 'face_eyes_r-eye-height2-incr': .3}, sculpt=dict(eye_tilt=-.0008, lid_fold=.0005), crease='double',
                            brow=dict(thick=.95, inner=.0118, span=.054, arch_h=.0026)),
}
for k_, v_ in PASS3.items():
    PASS2[k_]['cfg'].update(v_.get('cfg', {})); PASS2[k_]['sculpt'].update(v_.get('sculpt', {}))
    PASS2[k_].setdefault('brow', {}).update(v_.get('brow', {})); PASS2[k_]['crease'] = v_.get('crease', 'soft')
    if v_.get('mix'): EXTRA[k_]['mix'].update(v_['mix'])

ASSETS = {f'ka_human_hq_{k}_v2': make(k) for k in EXTRA}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
