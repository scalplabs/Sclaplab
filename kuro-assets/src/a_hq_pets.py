"""HQ rigged pets for drama scenes (realistic proportions, not toy-like): a Korean Jindo dog and a ginger cat.
Each is one sculpted skin mesh bound to a bone rig with heat weights, plus eyes and nose rigid to the head.
Clips (dog): idle (breathing, looking around, slow tail), walk (in place, 0.8 s cycle), sit, wag (fast tail), bark (head jerks),
  lie (lies down).  Clips (cat): idle, walk, sit, tail (tail sways), stretch, groom (paw licks).
Forward is -y like the KURO people.  run: python3 a_hq_pets.py [name ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from mathutils import Vector
from a_hero2 import sculpt, E, B, C
from a_human_hq3 import heat_skin, make_armature, select_only
from rig import bone_clip, cyc

PI = math.pi

SG = float(os.environ.get('PET_SG', 1)); TG = float(os.environ.get('PET_TG', 1))

def chain(a, b, r0, r1, n):
    out = []
    for i in range(n + 1):
        t = i / n; out.append(B(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)), r0 + (r1 - r0) * t))
    return out

def skin(rt, name, elems, m, arm, deform, res):
    ob = sculpt(name, elems, rt, m, res=res, smooth_it=10)
    uv_box(ob, .25)
    heat_skin(ob, arm, deform)
    return ob

def rigid(ob, arm, bone):
    vg = ob.vertex_groups.new(name=bone); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    ob.parent = arm

def L(v): return (v[0], v[1], v[2])
def mirror(v): return (-v[0], v[1], v[2])

# ================================================================ Jindo dog
def hq_dog(rt):
    up = (0, 0, 1); fw = (0, -1, 0)
    Bn = [('root', (0, 0, 0), (0, 0, .12), None, fw),
          ('hips', (0, .2, .47), (0, .06, .49), 'root', up),
          ('spine', (0, .06, .49), (0, -.1, .51), 'hips', up),
          ('chest', (0, -.1, .51), (0, -.2, .53), 'spine', up),
          ('neck', (0, -.19, .55), (0, -.25, .64), 'chest', up),
          ('head', (0, -.25, .64), (0, -.4, .64), 'neck', up),
          ('ear.L', (.05, -.27, .72), (.06, -.26, .8), 'head', fw), ('ear.R', (-.05, -.27, .72), (-.06, -.26, .8), 'head', fw),
          ('tail1', (0, .24, .52), (0, .3, .6), 'hips', fw), ('tail2', (0, .3, .6), (0, .26, .69), 'tail1', fw), ('tail3', (0, .26, .69), (0, .17, .67), 'tail2', fw)]
    for sd, sx in (('L', 1), ('R', -1)):
        x = .07 * sx
        Bn += [(f'f_upper.{sd}', (x, -.17, .44), (x, -.19, .27), 'chest', fw), (f'f_lower.{sd}', (x, -.19, .27), (x, -.18, .07), f'f_upper.{sd}', fw),
               (f'f_paw.{sd}', (x, -.18, .07), (x, -.23, .02), f'f_lower.{sd}', up),
               (f'b_thigh.{sd}', (x, .19, .45), (x, .13, .28), 'hips', fw), (f'b_shin.{sd}', (x, .13, .28), (x, .21, .12), f'b_thigh.{sd}', fw),
               (f'b_paw.{sd}', (x, .21, .12), (x, .17, .02), f'b_shin.{sd}', up)]
    arm = make_armature(rt, Bn)
    el = [E((0, .04, .49), .15, (.95, 1.45, .92)),                   # barrel body
          E((0, -.13, .5), .14, (1.0, .9, 1.05)),                    # chest
          E((0, -.18, .45), .11, (.95, .8, .9)),                      # brisket
          E((0, .18, .49), .12, (1.0, .9, .9)),                       # hips / croup
          E((0, -.03, .41), .1, (.95, 1.5, .55)),                     # belly
          E((0, -.21, .54), .1, (1.1, .8, 1.0)),                      # chest ruff
          ]
    el += chain((0, -.18, .56), (0, -.24, .63), .095, .085, 4)         # thick neck
    el += [E((0, -.29, .66), .085, (1.0, 1.0, .92)),                  # skull
           E((0, -.33, .63), .07, (1.15, .9, .8)),                    # cheeks
           E((0, -.39, .625), .046, (.95, 1.3, .8)),                  # muzzle
           E((0, -.42, .615), .03, (1.0, 1.0, .8)),                    # nose pad base
           E((0, -.37, .6), .04, (1.0, 1.2, .6)),                      # lower jaw
           ]
    for sx in (1, -1):
        el += [E((sx * .05, -.27, .76), .033, (.6, .35, 1.2)), E((sx * .048, -.275, .72), .038, (.75, .45, .75))]   # pricked ears
        x = .072 * sx
        el += chain((x, -.15, .46), (x, -.19, .28), .055, .045, 5) + chain((x, -.19, .28), (x, -.18, .08), .036, .032, 5)
        el += [E((x, -.205, .035), .036, (.95, 1.3, .6))]                                                  # front paw
        el += chain((x, .18, .47), (x, .13, .29), .078, .055, 5) + chain((x, .13, .29), (x, .21, .13), .042, .034, 5) + chain((x, .21, .13), (x, .19, .05), .032, .031, 3)
        el += [E((x, .175, .035), .036, (.95, 1.3, .6))]                                                   # hind paw
    el += chain((0, .25, .53), (0, .3, .61), .05, .052, 4) + chain((0, .3, .61), (0, .26, .7), .052, .05, 4) + chain((0, .26, .7), (0, .17, .67), .05, .04, 4)
    fur = mat('PET_JindoFur', 0xe8d6b4, 0, .85, ntex='fabric_gray_nrm.jpg', nstr=1.6)
    deform = [b[0] for b in Bn if b[0] != 'root']
    body = skin(rt, 'dog_body', el, fur, arm, deform, .011)
    # eyes, nose, inner ears, rigid to head
    face = []
    for sx in (1, -1):
        face.append(sphere(f'dog_eye{sx}', .013, (sx * .034, -.35, .68), mat('PET_Eye', 0x1a120c, 0, .05, coat=1), rt, 16, 10))
        face.append(sphere(f'dog_inner_ear{sx}', .02, (sx * .05, -.283, .76), mat('PET_InnerEar', 0xd8a890, 0, .7), rt, 10, 8, (.5, .2, 1.3)))
    face.append(sphere('dog_nose', .018, (0, -.445, .625), mat('PET_Nose', 0x141414, 0, .2, coat=.6), rt, 16, 10, (1.2, .9, .8)))
    face.append(sphere('dog_mouth', .012, (0, -.425, .595), mat('PET_Mouth', 0x2a1a18, 0, .5), rt, 10, 6, (2.0, .8, .4)))
    for o in face: rigid(o, arm, 'head')
    # clips
    d = 4.0
    bone_clip(arm, 'idle', {'chest': cyc(d, [(0, 0, 0), (.025, 0, 0)]), 'head': cyc(d, [(0, 0, 0), (.05, .25, 0), (0, 0, 0), (.03, -.3, 0)]),
                            'tail1': cyc(d, [(0, .15, 0), (0, -.15, 0), (0, .15, 0), (0, -.15, 0)]), 'ear.L': cyc(d, [(0, 0, 0), (.08, 0, 0)])}, dur=d)
    d = .8; th = .38
    walk = {f'f_upper.L': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]), f'f_upper.R': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]),
            f'f_lower.L': cyc(d, [(0, 0, 0), (-.5, 0, 0), (0, 0, 0), (0, 0, 0)]), f'f_lower.R': cyc(d, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (-.5, 0, 0)]),
            f'b_thigh.L': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]), f'b_thigh.R': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]),
            f'b_shin.L': cyc(d, [(0, 0, 0), (0, 0, 0), (.5, 0, 0), (0, 0, 0)]), f'b_shin.R': cyc(d, [(.5, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]),
            'head': cyc(d, [(.04, 0, 0), (0, 0, 0), (.04, 0, 0), (0, 0, 0)]), 'tail1': cyc(d, [(0, .2, 0), (0, -.2, 0)]),
            'spine': cyc(d, [(0, 0, .03), (0, 0, -.03)])}
    bone_clip(arm, 'walk', walk, {'hips': cyc(d, [(0, 0, 0), (0, .01, 0), (0, 0, 0), (0, .01, 0)])}, dur=d)
    d = 2.0
    SIT = {'hips': (SG * .6, 0, 0), 'spine': (SG * .08, 0, 0), 'f_upper.L': (-SG * .5, 0, 0), 'f_upper.R': (-SG * .5, 0, 0),
           'b_thigh.L': (TG * 1.7, 0, 0), 'b_thigh.R': (TG * 1.7, 0, 0), 'b_shin.L': (-TG * 2.1, 0, 0), 'b_shin.R': (-TG * 2.1, 0, 0),
           'b_paw.L': (TG * .4, 0, 0), 'b_paw.R': (TG * .4, 0, 0), 'neck': (-SG * .25, 0, 0), 'head': (-SG * .1, 0, 0)}
    bone_clip(arm, 'sit', {k: [(0, (0, 0, 0)), (.8, v), (d, v)] for k, v in SIT.items()}, {'hips': [(0, (0, 0, 0)), (.8, (0, .06, -.3)), (d, (0, .06, -.3))]}, dur=d, cyclic=False)
    d = 1.0
    bone_clip(arm, 'wag', {'tail1': cyc(d, [(0, .5, 0), (0, -.5, 0), (0, .5, 0), (0, -.5, 0), (0, .5, 0), (0, -.5, 0)]), 'tail2': cyc(d, [(0, .3, 0), (0, -.3, 0)] * 3),
                           'hips': cyc(d, [(0, 0, .05), (0, 0, -.05)] * 3)}, dur=d)
    d = 1.2
    bone_clip(arm, 'bark', {'head': [(0, (0, 0, 0)), (.15, (-.2, 0, 0)), (.3, (.1, 0, 0)), (.55, (-.2, 0, 0)), (.7, (.1, 0, 0)), (d, (0, 0, 0))],
                            'neck': [(0, (0, 0, 0)), (.15, (.12, 0, 0)), (.3, (0, 0, 0)), (.55, (.12, 0, 0)), (.7, (0, 0, 0)), (d, (0, 0, 0))],
                            'ear.L': [(0, (0, 0, 0)), (.2, (-.15, 0, 0)), (d, (0, 0, 0))], 'ear.R': [(0, (0, 0, 0)), (.2, (-.15, 0, 0)), (d, (0, 0, 0))]}, dur=d)
    d = 2.5
    lie = {'f_upper.L': (TG * 1.35, 0, 0), 'f_upper.R': (TG * 1.35, 0, 0), 'f_lower.L': (-TG * .1, 0, 0), 'f_lower.R': (-TG * .1, 0, 0),
           'f_paw.L': (-TG * .2, 0, 0), 'f_paw.R': (-TG * .2, 0, 0),
           'b_thigh.L': (TG * 1.35, 0, 0), 'b_thigh.R': (TG * 1.35, 0, 0), 'b_shin.L': (-TG * 2.3, 0, 0), 'b_shin.R': (-TG * 2.3, 0, 0),
           'neck': (-SG * .15, 0, 0), 'head': (SG * .1, 0, 0)}
    bone_clip(arm, 'lie', {k: [(0, (0, 0, 0)), (1.2, v), (d, v)] for k, v in lie.items()}, {'hips': [(0, (0, 0, 0)), (1.2, (0, 0, -.36)), (d, (0, 0, -.36))]}, dur=d, cyclic=False)
    return arm

# ================================================================ ginger cat
def hq_cat(rt, coat=None):
    up = (0, 0, 1); fw = (0, -1, 0)
    Bn = [('root', (0, 0, 0), (0, 0, .08), None, fw),
          ('hips', (0, .13, .26), (0, .03, .27), 'root', up),
          ('spine', (0, .03, .27), (0, -.08, .27), 'hips', up),
          ('chest', (0, -.08, .27), (0, -.14, .28), 'spine', up),
          ('neck', (0, -.14, .29), (0, -.19, .35), 'chest', up),
          ('head', (0, -.19, .35), (0, -.27, .35), 'neck', up),
          ('ear.L', (.03, -.2, .4), (.035, -.2, .45), 'head', fw), ('ear.R', (-.03, -.2, .4), (-.035, -.2, .45), 'head', fw)]
    tail = [(0, .16, .27), (0, .25, .25), (0, .33, .24), (0, .4, .26), (0, .46, .3), (0, .5, .36)]
    for i in range(5): Bn.append((f'tail{i + 1}', tail[i], tail[i + 1], 'hips' if i == 0 else f'tail{i}', fw))
    for sd, sx in (('L', 1), ('R', -1)):
        x = .045 * sx
        Bn += [(f'f_upper.{sd}', (x, -.11, .25), (x, -.12, .14), 'chest', fw), (f'f_lower.{sd}', (x, -.12, .14), (x, -.115, .03), f'f_upper.{sd}', fw),
               (f'f_paw.{sd}', (x, -.115, .03), (x, -.14, .01), f'f_lower.{sd}', up),
               (f'b_thigh.{sd}', (x, .13, .25), (x, .09, .15), 'hips', fw), (f'b_shin.{sd}', (x, .09, .15), (x, .15, .06), f'b_thigh.{sd}', fw),
               (f'b_paw.{sd}', (x, .15, .06), (x, .13, .01), f'b_shin.{sd}', up)]
    arm = make_armature(rt, Bn)
    el = [E((0, .02, .26), .09, (.9, 1.55, .9)), E((0, -.09, .27), .075, (.95, .9, 1.0)), E((0, .12, .25), .07, (1.0, .9, .95)),
          E((0, -.01, .21), .055, (.9, 1.6, .5))]
    el += chain((0, -.13, .29), (0, -.18, .34), .05, .045, 4)
    el += [E((0, -.215, .355), .056, (1.05, .95, .9)), E((0, -.262, .343), .024, (1.35, 1.0, .75)), E((0, -.245, .328), .028, (1.6, .85, .6))]
    for sx in (1, -1):
        el += [E((sx * .032, -.205, .415), .026, (.75, .3, 1.15))]
        x = .045 * sx
        el += chain((x, -.1, .25), (x, -.12, .15), .034, .027, 4) + chain((x, -.12, .15), (x, -.115, .04), .022, .019, 4) + [E((x, -.13, .02), .023, (.9, 1.2, .55))]
        el += chain((x, .13, .25), (x, .09, .16), .048, .036, 4) + chain((x, .09, .16), (x, .15, .07), .026, .022, 4) + chain((x, .15, .07), (x, .14, .03), .02, .019, 2)
        el += [E((x, .13, .02), .02, (.9, 1.2, .55))]
    for i in range(5): el += chain(tail[i], tail[i + 1], .022 - i * .002, .02 - i * .002, 3)
    def tabby(im, d):
        import random as _r
        W, H = im.size; d.rectangle([0, 0, W, H], fill=(214, 128, 56)); rr = _r.Random(3)
        for k in range(900):
            x, y = rr.randint(0, W), rr.randint(0, H); c = rr.choice(((176, 96, 40), (232, 156, 84), (200, 112, 48)))
            d.ellipse([x, y, x + rr.randint(8, 26), y + rr.randint(8, 26)], fill=c)
        for k in range(1500):
            x, y = rr.randint(0, W), rr.randint(0, H); d.line([(x, y), (x + rr.randint(-3, 3), y + 7)], fill=(240, 180, 110), width=1)
    from a_props_hd3 import _tex
    if coat:
        from human_parts2 import use_vcol
        fur = use_vcol(mat('PET_CatFur_' + coat['name'], 0xffffff, 0, coat.get('rough', .8), ntex='fabric_gray_nrm.jpg', nstr=1.4))
    else:
        fur = mat('PET_TabbyFur', 0xffffff, 0, .85, tex=_tex('pet_ginger.jpg', (512, 512), tabby), ntex='fabric_gray_nrm.jpg', nstr=1.4)
    deform = [b[0] for b in Bn if b[0] != 'root']
    sculpt_ob = sculpt('cat_body', el, rt, fur, res=.007, smooth_it=10)
    uv_box(sculpt_ob, .16)
    if coat: coat['paint'](sculpt_ob)
    heat_skin(sculpt_ob, arm, deform)
    face = []
    for sx in (1, -1):
        face.append(sphere(f'cat_eye{sx}', .011, (sx * .024, -.262, .372), mat('PET_CatEye' + ('_' + coat['name'] if coat else ''), coat['eye'] if coat else 0x9ab830, 0, .05, coat=1), rt, 16, 10, (1, .6, 1)))
        face.append(sphere(f'cat_pupil{sx}', .006, (sx * .024, -.272, .372), mat('PET_Pupil', 0x080808, 0, .05, coat=1), rt, 10, 8, (.4, .3, 1.1)))
        face.append(sphere(f'cat_inner_ear{sx}', .015, (sx * .03, -.213, .41), mat('PET_CatInnerEar', 0xe8b0a0, 0, .7), rt, 10, 8, (.5, .2, 1.1)))
    face.append(sphere('cat_nose', .007, (0, -.288, .35), mat('PET_CatNose' + ('_' + coat['name'] if coat else ''), coat.get('nose', 0xd88a8a) if coat else 0xd88a8a, 0, .4), rt, 10, 8, (1.3, .8, .8)))
    for k in range(6):
        sx = 1 if k < 3 else -1; z = .335 + (k % 3) * .006
        o = cyl(f'cat_whisker{k}', .0008, .07, (sx * .02, -.27, z), mat('PET_Whisker', 0xf4f4f0, 0, .5), rt, 4, rot=(0, sx * (PI / 2 - .1 + (k % 3) * .1), 0))
        face.append(o)
    for o in face: rigid(o, arm, 'head')
    d = 4.0
    bone_clip(arm, 'idle', {'chest': cyc(d, [(0, 0, 0), (.02, 0, 0)]), 'head': cyc(d, [(0, 0, 0), (.04, .3, 0), (0, 0, 0), (0, -.25, 0)]),
                            'tail2': cyc(d, [(0, .2, 0), (0, -.2, 0)]), 'tail4': cyc(d, [(0, .3, 0), (0, -.3, 0)]),
                            'ear.L': [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (1.6, (0, 0, -.4)), (1.8, (0, 0, 0)), (d, (0, 0, 0))]}, dur=d)
    d = .9; th = .4
    bone_clip(arm, 'walk', {'f_upper.L': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]), 'f_upper.R': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]),
                            'f_lower.L': cyc(d, [(0, 0, 0), (-.6, 0, 0), (0, 0, 0), (0, 0, 0)]), 'f_lower.R': cyc(d, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (-.6, 0, 0)]),
                            'b_thigh.L': cyc(d, [(-th, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]), 'b_thigh.R': cyc(d, [(th, 0, 0), (0, 0, 0), (-th, 0, 0), (0, 0, 0)]),
                            'b_shin.L': cyc(d, [(0, 0, 0), (0, 0, 0), (.55, 0, 0), (0, 0, 0)]), 'b_shin.R': cyc(d, [(.55, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]),
                            'tail1': cyc(d, [(0, .1, 0), (0, -.1, 0)]), 'tail3': cyc(d, [(0, .15, 0), (0, -.15, 0)])}, dur=d)
    d = 2.0
    CSIT = {'hips': (.65, 0, 0), 'spine': (.1, 0, 0), 'f_upper.L': (-.55, 0, 0), 'f_upper.R': (-.55, 0, 0),
            'b_thigh.L': (1.75, 0, 0), 'b_thigh.R': (1.75, 0, 0), 'b_shin.L': (-2.2, 0, 0), 'b_shin.R': (-2.2, 0, 0),
            'b_paw.L': (.4, 0, 0), 'b_paw.R': (.4, 0, 0), 'neck': (-.25, 0, 0), 'head': (-.1, 0, 0), 'tail1': (-.6, .5, 0), 'tail2': (0, .5, 0)}
    bone_clip(arm, 'sit', {k: [(0, (0, 0, 0)), (.8, v), (d, v)] for k, v in CSIT.items()}, {'hips': [(0, (0, 0, 0)), (.8, (0, .04, -.17)), (d, (0, .04, -.17))]}, dur=d, cyclic=False)
    d = 2.0
    bone_clip(arm, 'tail', {f'tail{i + 1}': cyc(d, [(0, .25 + .05 * i, 0), (0, -.25 - .05 * i, 0)]) for i in range(5)}, dur=d)
    d = 2.4
    bone_clip(arm, 'stretch', {'f_upper.L': [(0, (0, 0, 0)), (.8, (.9, 0, 0)), (1.6, (.9, 0, 0)), (d, (0, 0, 0))], 'f_upper.R': [(0, (0, 0, 0)), (.8, (.9, 0, 0)), (1.6, (.9, 0, 0)), (d, (0, 0, 0))],
                               'chest': [(0, (0, 0, 0)), (.8, (.25, 0, 0)), (1.6, (.25, 0, 0)), (d, (0, 0, 0))], 'head': [(0, (0, 0, 0)), (.8, (-.3, 0, 0)), (1.6, (-.3, 0, 0)), (d, (0, 0, 0))],
                               'tail1': [(0, (0, 0, 0)), (.8, (-.6, 0, 0)), (1.6, (-.6, 0, 0)), (d, (0, 0, 0))]},
              {'chest': [(0, (0, 0, 0)), (.8, (0, 0, -.06)), (1.6, (0, 0, -.06)), (d, (0, 0, 0))]}, dur=d)
    d = 2.0
    bone_clip(arm, 'groom', {'f_upper.R': cyc(d, [(1.2, 0, .2), (1.4, 0, .25)] * 2), 'f_lower.R': cyc(d, [(-1.6, 0, 0), (-1.8, 0, 0)] * 2),
                             'head': cyc(d, [(-.35, -.3, 0), (-.45, -.25, 0)] * 2), 'neck': cyc(d, [(-.2, 0, 0), (-.25, 0, 0)] * 2)}, dur=d)
    return arm

hq_dog.keep_origin = False
hq_cat.keep_origin = False
ASSETS = {'ka_hq_dog_jindo': hq_dog, 'ka_hq_cat_ginger': hq_cat}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
