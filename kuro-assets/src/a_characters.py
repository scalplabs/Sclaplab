"""Batch 6: rigged characters (skeleton + skinned mesh + clips).  run: python3 a_characters.py [name ...]
Humans share one skeleton (bone names below), so a clip from one plays on any of them:
  hips, spine, chest, neck, head, upper_arm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R
Clips are in place (no root travel): move the model yourself while 'walk'/'run' plays.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from rig import armature, Skin, bone_clip, cyc
from mathutils import Vector

TEAL, MAG = 0x15aba4, 0xdb078f

# ------------------------------------------------------------ human skeleton
def human_bones(s=1.0, kid=False):
    def P(x, y, z): return (x * s, y * s, z * s)
    b = [('hips', P(0, 0, .95), P(0, 0, 1.08), None), ('spine', P(0, 0, 1.08), P(0, 0, 1.28), 'hips'),
         ('chest', P(0, 0, 1.28), P(0, 0, 1.46), 'spine'), ('neck', P(0, 0, 1.46), P(0, 0, 1.56), 'chest'),
         ('head', P(0, 0, 1.56), P(0, 0, 1.80), 'neck')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'upper_arm.{side}', P(.19 * sx, 0, 1.42), P(.22 * sx, 0, 1.14), 'chest'),
              (f'forearm.{side}', P(.22 * sx, 0, 1.14), P(.24 * sx, -.01, .89), f'upper_arm.{side}'),
              (f'hand.{side}', P(.24 * sx, -.01, .89), P(.245 * sx, -.01, .79), f'forearm.{side}'),
              (f'thigh.{side}', P(.09 * sx, 0, .93), P(.09 * sx, 0, .52), 'hips'),
              (f'shin.{side}', P(.09 * sx, 0, .52), P(.09 * sx, .01, .09), f'thigh.{side}'),
              (f'foot.{side}', P(.09 * sx, .01, .09), P(.09 * sx, -.13, .02), f'shin.{side}')]
    return b

def human_mesh(arm, s, mats, style):
    """mats index: 0 skin, 1 top, 2 bottom, 3 shoes, 4 hair, 5 eyes, 6 extra"""
    sk = Skin()
    def P(x, y, z): return (x * s, y * s, z * s)
    hs = style.get('head', 1.0)
    wood = style.get('mannequin', False)
    sleeve = 0 if style.get('short_sleeve') else 1
    # torso
    sk.sphere(P(0, 0, .97), .15 * s, 'hips', 2, (1.15, .8, .75))
    sk.capsule(P(0, 0, 1.0), P(0, 0, 1.24), .125 * s, .135 * s, 'spine', 1)
    sk.sphere(P(0, 0, 1.355), .16 * s, 'chest', 1, (1.15, .76, 1.0))
    sk.capsule(P(0, 0, 1.43), P(0, 0, 1.56), .048 * s, .045 * s, 'neck', 0)
    sk.sphere(P(0, -.01, 1.665 + (hs - 1) * .05), .108 * s * hs, 'head', 0, (.9, 1.0, 1.14))
    if not wood:
        sk.sphere(P(-.034 * hs, -.098 * hs, 1.675 + (hs - 1) * .06), .012 * s * hs, 'head', 5, seg=10, ring=6)
        sk.sphere(P(.034 * hs, -.098 * hs, 1.675 + (hs - 1) * .06), .012 * s * hs, 'head', 5, seg=10, ring=6)
        sk.sphere(P(0, -.11 * hs, 1.645 + (hs - 1) * .06), .016 * s * hs, 'head', 0, (.8, 1, 1.1), seg=10, ring=6)
        hair = style.get('hair', 'short')
        if hair:
            sk.sphere(P(0, .012, 1.70 + (hs - 1) * .06), .113 * s * hs, 'head', 4, (.94, 1.0, 1.0))
            if hair == 'long':
                sk.capsule(P(0, .06, 1.66), P(0, .07, 1.38), .1 * s, .085 * s, 'head', 4)
            if hair == 'bun':
                sk.sphere(P(0, .07, 1.80), .05 * s, 'head', 4)
        if style.get('beard'):
            sk.sphere(P(0, -.06, 1.585), .075 * s, 'head', 4, (1.0, .8, 1.0))
    for side, sx in (('L', 1), ('R', -1)):
        sk.sphere(P(.185 * sx, 0, 1.40), .062 * s, f'upper_arm.{side}', 1)
        sk.capsule(P(.19 * sx, 0, 1.40), P(.22 * sx, 0, 1.14), .054 * s, .044 * s, f'upper_arm.{side}', 1)
        sk.capsule(P(.22 * sx, 0, 1.14), P(.24 * sx, -.01, .9), .042 * s, .033 * s, f'forearm.{side}', sleeve)
        sk.sphere(P(.243 * sx, -.012, .84), .042 * s, f'hand.{side}', 0, (.55, .9, 1.35))
        sk.capsule(P(.09 * sx, 0, .92), P(.09 * sx, 0, .52), .074 * s, .056 * s, f'thigh.{side}', 2)
        sk.capsule(P(.09 * sx, 0, .52), P(.09 * sx, .01, .1), .054 * s, .04 * s, f'shin.{side}', 2 if not style.get('bare_legs') else 0)
        sk.sphere(P(.09 * sx, -.045, .045), .05 * s, f'foot.{side}', 3, (.95, 2.0, .85))
    if style.get('tunic'):
        sk.lathe([(.17, 0), (.2, -.1), (.24, -.33), (.25, -.36)], P(0, 0, .99), 'hips', 6, n=28, scale=(1.1 * s, .85 * s))
        sk.capsule(P(-.16, -.02, 1.45), P(.15, .02, 1.0), .04 * s, .04 * s, 'chest', 6)
    if style.get('tie'):
        sk.box(P(0, -.122, 1.33), (.04 * s, .01 * s, .2 * s), 'chest', 6)
    ob = sk.done('body', mats, arm)
    if style.get('nametag'):
        # lanyard + card on the chest: material 'NameTag' with 0..1 UV (swap in a canvas texture)
        sk2 = Skin()
        sk2.capsule(P(-.07, -.1, 1.47), P(0, -.13, 1.27), .004 * s, .004 * s, 'chest', 0, seg=6, ring=4)
        sk2.capsule(P(.07, -.1, 1.47), P(0, -.13, 1.27), .004 * s, .004 * s, 'chest', 0, seg=6, ring=4)
        lan = sk2.done('lanyard', [mat('Lanyard', TEAL, 0, .6)], arm)
        card = mesh_obj('name_tag', [(-.05 * s, -.135 * s, 1.17 * s), (.05 * s, -.135 * s, 1.17 * s), (.05 * s, -.135 * s, 1.27 * s), (-.05 * s, -.135 * s, 1.27 * s)], [(0, 1, 2, 3)], mat('NameTag', 0xf7f7f4, 0, .5), arm)
        uvl = card.data.uv_layers.new()
        for i, l in enumerate(card.data.loops): uvl.data[i].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][l.vertex_index]
        vg = card.vertex_groups.new(name='chest'); vg.add([0, 1, 2, 3], 1.0, 'REPLACE')
        card.modifiers.new('arm', 'ARMATURE').object = arm
    return ob

def human_clips(arm):
    Z = (0, 0, 0)
    def arms_rest(d, a=.07):
        return {'upper_arm.L': [(0, (0, 0, a)), (d, (0, 0, a))], 'upper_arm.R': [(0, (0, 0, -a)), (d, (0, 0, -a))]}
    # idle (4s): breathing, weight shift, small head turns
    r = arms_rest(4)
    r.update({'chest': cyc(4, [(0, 0, 0), (.03, 0, 0)]), 'head': cyc(4, [(0, 0, 0), (.04, .0, .08), (0, 0, 0), (.02, 0, -.06)]),
              'spine': cyc(4, [(0, .02, 0), (0, -.02, 0)]),
              'upper_arm.L': cyc(4, [(0, 0, .07), (.04, 0, .09)]), 'upper_arm.R': cyc(4, [(0, 0, -.07), (.04, 0, -.09)])})
    bone_clip(arm, 'idle', r, dur=4)
    # walk (1s cycle)
    def gait(d, th, sh, ar, bob, lean=0.0):
        h = d / 2
        rr = {'thigh.L': cyc(d, [(th, 0, 0), (0, 0, 0), (-th * .9, 0, 0), (0, 0, 0)]),
              'thigh.R': cyc(d, [(-th * .9, 0, 0), (0, 0, 0), (th, 0, 0), (0, 0, 0)]),
              'shin.L': cyc(d, [(-.05, 0, 0), (-sh, 0, 0), (-.15, 0, 0), (-sh * .4, 0, 0)]),
              'shin.R': cyc(d, [(-.15, 0, 0), (-sh * .4, 0, 0), (-.05, 0, 0), (-sh, 0, 0)]),
              'foot.L': cyc(d, [(.25, 0, 0), (0, 0, 0), (-.2, 0, 0), (0, 0, 0)]),
              'foot.R': cyc(d, [(-.2, 0, 0), (0, 0, 0), (.25, 0, 0), (0, 0, 0)]),
              'upper_arm.L': cyc(d, [(-ar, 0, .07), (0, 0, .07), (ar, 0, .07), (0, 0, .07)]),
              'upper_arm.R': cyc(d, [(ar, 0, -.07), (0, 0, -.07), (-ar, 0, -.07), (0, 0, -.07)]),
              'forearm.L': cyc(d, [(.25, 0, 0), (.4, 0, 0)]), 'forearm.R': cyc(d, [(.4, 0, 0), (.25, 0, 0)]),
              'spine': cyc(d, [(lean, .06, 0), (lean, 0, 0), (lean, -.06, 0), (lean, 0, 0)]),
              'hips': cyc(d, [(0, -.06, 0), (0, 0, 0), (0, .06, 0), (0, 0, 0)])}
        ll = {'hips': cyc(d, [(0, -bob, 0), (0, bob * .3, 0), (0, -bob, 0), (0, bob * .3, 0)])}
        return rr, ll
    rr, ll = gait(1.0, .45, .75, .35, .025); bone_clip(arm, 'walk', rr, ll, dur=1.0)
    rr, ll = gait(.66, .8, 1.5, .9, .05, lean=.15)
    rr['forearm.L'] = [(0, (1.3, 0, 0)), (.66, (1.3, 0, 0))]; rr['forearm.R'] = [(0, (1.3, 0, 0)), (.66, (1.3, 0, 0))]
    bone_clip(arm, 'run', rr, ll, dur=.66)
    # wave (2s)
    r = arms_rest(2); r['upper_arm.R'] = [(0, (0, 0, -.07)), (.35, (2.2, 0, .9)), (1.65, (2.2, 0, .9)), (2, (0, 0, -.07))]
    r['forearm.R'] = [(0, Z), (.35, (0, 0, .3)), (.6, (0, 0, -.5)), (.85, (0, 0, .3)), (1.1, (0, 0, -.5)), (1.35, (0, 0, .3)), (1.65, (0, 0, 0)), (2, Z)]
    r['head'] = [(0, Z), (.4, (0, 0, -.12)), (1.6, (0, 0, -.12)), (2, Z)]
    bone_clip(arm, 'wave', r, dur=2)
    # raise_hand (1.5s, ends holding the hand up: play once, clampWhenFinished)
    r = arms_rest(1.5); r['upper_arm.R'] = [(0, (0, 0, -.07)), (.6, (2.95, 0, .15)), (1.5, (2.95, 0, .15))]
    r['forearm.R'] = [(0, Z), (.6, (.15, 0, 0)), (1.5, (.15, 0, 0))]
    r['chest'] = [(0, Z), (.6, (0, .06, 0)), (1.5, (0, .06, 0))]
    bone_clip(arm, 'raise_hand', r, dur=1.5)
    # point (1.5s, holds): right arm points forward and a little down
    r = arms_rest(1.5); r['upper_arm.R'] = [(0, (0, 0, -.07)), (.5, (1.25, 0, .1)), (1.5, (1.25, 0, .1))]
    r['forearm.R'] = [(0, Z), (.5, (.05, 0, 0)), (1.5, (.05, 0, 0))]
    r['head'] = [(0, Z), (.5, (.15, 0, 0)), (1.5, (.15, 0, 0))]
    bone_clip(arm, 'point', r, dur=1.5)
    # nod (1.5s)
    r = arms_rest(1.5); r['head'] = [(0, Z), (.3, (.3, 0, 0)), (.6, (-.05, 0, 0)), (.9, (.3, 0, 0)), (1.2, (0, 0, 0)), (1.5, Z)]
    bone_clip(arm, 'nod', r, dur=1.5)
    # cheer (1s loop): both arms up, shaking
    r = {'upper_arm.L': cyc(1, [(2.7, 0, -.5), (2.9, 0, -.35)]), 'upper_arm.R': cyc(1, [(2.7, 0, .5), (2.9, 0, .35)]),
         'forearm.L': cyc(1, [(.2, 0, 0), (0, 0, 0)]), 'forearm.R': cyc(1, [(.2, 0, 0), (0, 0, 0)]),
         'head': cyc(1, [(-.2, 0, 0), (-.25, 0, 0)])}
    bone_clip(arm, 'cheer', r, {'hips': cyc(1, [(0, 0, 0), (0, .04, 0)])}, dur=1)
    # slump (2s, holds): head bowed, shoulders forward (EP07 "can't present")
    r = arms_rest(2, .03); r.update({'chest': [(0, Z), (1, (.3, 0, 0)), (2, (.3, 0, 0))], 'neck': [(0, Z), (1, (.2, 0, 0)), (2, (.2, 0, 0))],
                                    'head': [(0, Z), (1, (.45, 0, 0)), (2, (.45, 0, 0))], 'spine': [(0, Z), (1, (.1, 0, 0)), (2, (.1, 0, 0))]})
    bone_clip(arm, 'slump', r, dur=2)
    # stand_phone (3s loop): looking at a phone held in the right hand
    def phone_arms(d):
        return {'upper_arm.R': [(0, (.55, 0, .12)), (d, (.55, 0, .12))], 'forearm.R': cyc(d, [(1.45, 0, -.25), (1.5, 0, -.25)]),
                'hand.R': [(0, (-.3, 0, 0)), (d, (-.3, 0, 0))],
                'upper_arm.L': [(0, (.35, 0, -.05)), (d, (.35, 0, -.05))], 'forearm.L': [(0, (1.3, 0, .35)), (d, (1.3, 0, .35))],
                'neck': [(0, (.2, 0, 0)), (d, (.2, 0, 0))], 'head': cyc(d, [(.35, 0, 0), (.4, 0, .03)])}
    r = phone_arms(3); r['chest'] = [(0, (.08, 0, 0)), (3, (.08, 0, 0))]
    bone_clip(arm, 'stand_phone', r, dur=3)
    # sit (2s loop, sitting on a ~0.45m seat placed under the hips)
    def sit_legs(d):
        return {'thigh.L': [(0, (1.5, 0, .06)), (d, (1.5, 0, .06))], 'thigh.R': [(0, (1.5, 0, -.06)), (d, (1.5, 0, -.06))],
                'shin.L': [(0, (-1.5, 0, 0)), (d, (-1.5, 0, 0))], 'shin.R': [(0, (-1.5, 0, 0)), (d, (-1.5, 0, 0))]}
    SL = {'hips': [(0, (0, -.43, 0)), (2, (0, -.43, 0))]}
    r = sit_legs(2); r.update({'upper_arm.L': [(0, (.35, 0, .05)), (2, (.35, 0, .05))], 'upper_arm.R': [(0, (.35, 0, -.05)), (2, (.35, 0, -.05))],
                               'forearm.L': [(0, (.9, 0, 0)), (2, (.9, 0, 0))], 'forearm.R': [(0, (.9, 0, 0)), (2, (.9, 0, 0))],
                               'chest': cyc(2, [(0, 0, 0), (.03, 0, 0)])})
    bone_clip(arm, 'sit', r, SL, dur=2)
    r = sit_legs(3); r.update(phone_arms(3)); r['chest'] = [(0, (.3, 0, 0)), (3, (.3, 0, 0))]; r['spine'] = [(0, (.12, 0, 0)), (3, (.12, 0, 0))]
    bone_clip(arm, 'sit_phone', r, {'hips': [(0, (0, -.43, 0)), (3, (0, -.43, 0))]}, dur=3)
    # ---- batch 26: more acting clips ----
    def hold(d, v): return [(0, v), (d, v)]
    def arc(d, v, a=.3, b=None):   # ease in to v, hold, ease out (one-shot gesture)
        b = d - a if b is None else b
        return [(0, Z), (a, v), (b, v), (d, Z)]
    # clap (1s loop): two claps a second
    r = {'upper_arm.L': cyc(.5, [(1.0, 0, -.8), (1.0, 0, -.4)]), 'upper_arm.R': cyc(.5, [(1.0, 0, .8), (1.0, 0, .4)]),
         'forearm.L': hold(1, (.7, 0, -.45)), 'forearm.R': hold(1, (.7, 0, .45)), 'head': cyc(1, [(-.05, 0, 0), (-.1, 0, 0)])}
    r['upper_arm.L'] += [(t + .5, v) for t, v in r['upper_arm.L'][1:]]; r['upper_arm.R'] += [(t + .5, v) for t, v in r['upper_arm.R'][1:]]
    bone_clip(arm, 'clap', r, dur=1)
    # think (3s loop): hand on chin, other arm across the waist, head tilted
    r = {'upper_arm.R': hold(3, (.75, 0, .3)), 'forearm.R': hold(3, (2.15, 0, 0)), 'hand.R': hold(3, (-.4, 0, 0)),
         'upper_arm.L': hold(3, (.35, 0, -.25)), 'forearm.L': hold(3, (1.5, 0, .5)),
         'head': cyc(3, [(.08, .12, .1), (.08, .16, .14)]), 'neck': hold(3, (.05, 0, 0))}
    bone_clip(arm, 'think', r, dur=3)
    # shrug (1.4s one-shot)
    r = {'upper_arm.L': arc(1.4, (.25, 0, .45)), 'upper_arm.R': arc(1.4, (.25, 0, -.45)),
         'forearm.L': arc(1.4, (1.3, 0, -.5)), 'forearm.R': arc(1.4, (1.3, 0, .5)),
         'chest': arc(1.4, (-.05, 0, 0)), 'head': arc(1.4, (0, .22, 0)), 'neck': arc(1.4, (-.08, 0, 0))}
    bone_clip(arm, 'shrug', r, dur=1.4)
    # facepalm (2s, holds)
    r = arms_rest(2); r.update({'upper_arm.R': [(0, (0, 0, -.07)), (.5, (.95, 0, .35)), (2, (.95, 0, .35))],
                                'forearm.R': [(0, Z), (.5, (2.3, 0, 0)), (2, (2.3, 0, 0))], 'hand.R': hold(2, (-.3, 0, 0)),
                                'head': [(0, Z), (.5, (.35, 0, 0)), (2, (.4, 0, 0))], 'chest': [(0, Z), (.5, (.12, 0, 0)), (2, (.12, 0, 0))]})
    bone_clip(arm, 'facepalm', r, dur=2)
    # bow (2.4s one-shot): Korean polite bow, hands together in front
    r = {'spine': arc(2.4, (.55, 0, 0), .7, 1.6), 'chest': arc(2.4, (.25, 0, 0), .7, 1.6), 'head': arc(2.4, (.15, 0, 0), .7, 1.6),
         'upper_arm.L': arc(2.4, (.3, 0, -.22), .5, 1.8), 'upper_arm.R': arc(2.4, (.3, 0, .22), .5, 1.8),
         'forearm.L': arc(2.4, (.5, 0, 0), .5, 1.8), 'forearm.R': arc(2.4, (.5, 0, 0), .5, 1.8)}
    bone_clip(arm, 'bow', r, dur=2.4)
    # jump (1.1s one-shot)
    r = {'thigh.L': [(0, Z), (.25, (.8, 0, 0)), (.45, (-.05, 0, 0)), (.7, (.3, 0, 0)), (.85, (.8, 0, 0)), (1.1, Z)],
         'thigh.R': [(0, Z), (.25, (.8, 0, 0)), (.45, (-.05, 0, 0)), (.7, (.3, 0, 0)), (.85, (.8, 0, 0)), (1.1, Z)],
         'shin.L': [(0, Z), (.25, (-1.4, 0, 0)), (.45, (-.1, 0, 0)), (.7, (-.6, 0, 0)), (.85, (-1.4, 0, 0)), (1.1, Z)],
         'shin.R': [(0, Z), (.25, (-1.4, 0, 0)), (.45, (-.1, 0, 0)), (.7, (-.6, 0, 0)), (.85, (-1.4, 0, 0)), (1.1, Z)],
         'foot.L': [(0, Z), (.25, (.6, 0, 0)), (.45, (-.4, 0, 0)), (.85, (.6, 0, 0)), (1.1, Z)],
         'foot.R': [(0, Z), (.25, (.6, 0, 0)), (.45, (-.4, 0, 0)), (.85, (.6, 0, 0)), (1.1, Z)],
         'upper_arm.L': [(0, (0, 0, .07)), (.25, (-.5, 0, .1)), (.5, (2.8, 0, -.3)), (.8, (1.0, 0, .2)), (1.1, (0, 0, .07))],
         'upper_arm.R': [(0, (0, 0, -.07)), (.25, (-.5, 0, -.1)), (.5, (2.8, 0, .3)), (.8, (1.0, 0, -.2)), (1.1, (0, 0, -.07))],
         'spine': [(0, Z), (.25, (.3, 0, 0)), (.5, (-.1, 0, 0)), (.85, (.3, 0, 0)), (1.1, Z)]}
    bone_clip(arm, 'jump', r, {'hips': [(0, Z), (.25, (0, -.2, 0)), (.55, (0, .38, 0)), (.75, (0, .2, 0)), (.85, (0, -.2, 0)), (1.1, Z)]}, dur=1.1)
    # laugh (1.2s loop): leaning back, hands on belly, shaking
    r = {'upper_arm.L': hold(1.2, (.35, 0, -.05)), 'upper_arm.R': hold(1.2, (.35, 0, .05)),
         'forearm.L': hold(1.2, (1.45, 0, .35)), 'forearm.R': hold(1.2, (1.45, 0, -.35)),
         'chest': cyc(1.2, [(-.12, 0, 0), (-.2, 0, 0), (-.12, 0, 0), (-.2, 0, 0)]), 'head': cyc(1.2, [(-.3, 0, 0), (-.38, 0, .05), (-.3, 0, 0), (-.38, 0, -.05)]),
         'spine': hold(1.2, (-.05, 0, 0))}
    bone_clip(arm, 'laugh', r, dur=1.2)
    # cry (2s loop): both hands to the face, shoulders shaking
    r = {'upper_arm.L': hold(2, (.95, 0, -.35)), 'upper_arm.R': hold(2, (.95, 0, .35)),
         'forearm.L': cyc(2, [(2.4, 0, .4), (2.45, 0, .4)]), 'forearm.R': cyc(2, [(2.4, 0, -.4), (2.45, 0, -.4)]),
         'head': hold(2, (.38, 0, 0)), 'chest': cyc(.5, [(.15, 0, 0), (.2, 0, 0)])}
    r['chest'] = [(t, v) for t, v in r['chest']] + [(t + .5, v) for t, v in r['chest'][1:]] + [(t + 1, v) for t, v in r['chest'][1:]] + [(t + 1.5, v) for t, v in r['chest'][1:]]
    bone_clip(arm, 'cry', r, dur=2)
    # surprised (1.2s, holds): hop back, hands up beside the head
    r = {'upper_arm.L': [(0, (0, 0, .07)), (.2, (1.6, 0, -.6)), (1.2, (1.5, 0, -.5))], 'upper_arm.R': [(0, (0, 0, -.07)), (.2, (1.6, 0, .6)), (1.2, (1.5, 0, .5))],
         'forearm.L': [(0, Z), (.2, (1.2, 0, 0)), (1.2, (1.1, 0, 0))], 'forearm.R': [(0, Z), (.2, (1.2, 0, 0)), (1.2, (1.1, 0, 0))],
         'head': [(0, Z), (.2, (-.25, 0, 0)), (1.2, (-.15, 0, 0))], 'chest': [(0, Z), (.2, (-.15, 0, 0)), (1.2, (-.1, 0, 0))]}
    bone_clip(arm, 'surprised', r, {'hips': [(0, Z), (.15, (0, .06, .04)), (.3, (0, 0, .08)), (1.2, (0, 0, .08))]}, dur=1.2)
    # head_shake (1.5s): "no"
    r = arms_rest(1.5); r['head'] = [(0, Z), (.25, (0, 0, .35)), (.5, (0, 0, -.35)), (.75, (0, 0, .35)), (1.0, (0, 0, -.35)), (1.25, (0, 0, 0)), (1.5, Z)]
    bone_clip(arm, 'head_shake', r, dur=1.5)
    # look_around (4s loop)
    r = arms_rest(4); r.update({'head': cyc(4, [(0, 0, 0), (-.05, 0, .65), (0, 0, 0), (-.05, 0, -.65)]), 'chest': cyc(4, [(0, 0, 0), (0, 0, .2), (0, 0, 0), (0, 0, -.2)])})
    bone_clip(arm, 'look_around', r, dur=4)
    # dance (1s loop): bounce, hip sway, arms pumping
    r = {'hips': cyc(1, [(0, 0, .2), (0, 0, -.2)]), 'chest': cyc(1, [(0, 0, -.25), (0, 0, .25)]), 'head': cyc(.5, [(.1, 0, 0), (-.05, 0, 0)]),
         'upper_arm.L': cyc(1, [(2.4, 0, -.3), (.6, 0, .4)]), 'upper_arm.R': cyc(1, [(.6, 0, -.4), (2.4, 0, .3)]),
         'forearm.L': cyc(1, [(.3, 0, 0), (1.5, 0, 0)]), 'forearm.R': cyc(1, [(1.5, 0, 0), (.3, 0, 0)]),
         'thigh.L': cyc(.5, [(.25, 0, 0), (0, 0, 0)]), 'thigh.R': cyc(.5, [(0, 0, 0), (.25, 0, 0)]),
         'shin.L': cyc(.5, [(-.45, 0, 0), (0, 0, 0)]), 'shin.R': cyc(.5, [(0, 0, 0), (-.45, 0, 0)])}
    r['head'] = r['head'] + [(t + .5, v) for t, v in r['head'][1:]]
    for b in ('thigh.L', 'thigh.R', 'shin.L', 'shin.R'): r[b] = r[b] + [(t + .5, v) for t, v in r[b][1:]]
    bone_clip(arm, 'dance', r, {'hips': cyc(.5, [(0, 0, 0), (0, -.05, 0)]) + [(t + .5, v) for t, v in cyc(.5, [(0, 0, 0), (0, -.05, 0)])[1:]]}, dur=1)
    # sit_type (2s loop): sitting, typing on a keyboard in front (desk ~0.75 m)
    r = sit_legs(2); r.update({'upper_arm.L': hold(2, (.55, 0, -.05)), 'upper_arm.R': hold(2, (.55, 0, .05)),
                               'forearm.L': hold(2, (1.0, 0, -.15)), 'forearm.R': hold(2, (1.0, 0, .15)),
                               'hand.L': cyc(.25, [(.1, 0, 0), (-.1, 0, 0)]) , 'hand.R': cyc(.25, [(-.1, 0, 0), (.1, 0, 0)]),
                               'head': cyc(2, [(.15, 0, 0), (.18, 0, .04)]), 'chest': hold(2, (.1, 0, 0))})
    for b in ('hand.L', 'hand.R'): r[b] = [(t + k * .25, v) for k in range(8) for t, v in (r[b] if k == 0 else r[b][1:])]
    bone_clip(arm, 'sit_type', r, SL, dur=2)
    # sit_sleep (3s loop): asleep on the desk, head on folded arms
    r = sit_legs(3); r.update({'spine': hold(3, (.35, 0, 0)), 'chest': cyc(3, [(.45, 0, 0), (.5, 0, 0)]), 'neck': hold(3, (.2, 0, 0)), 'head': hold(3, (.3, 0, .5)),
                               'upper_arm.L': hold(3, (1.25, 0, -.35)), 'upper_arm.R': hold(3, (1.25, 0, .35)),
                               'forearm.L': hold(3, (1.6, 0, 0)), 'forearm.R': hold(3, (1.6, 0, 0))})
    bone_clip(arm, 'sit_sleep', r, {'hips': hold(3, (0, -.43, 0))}, dur=3)
    # sit_think (3s loop): sitting, chin on hand, elbow on the desk
    r = sit_legs(3); r.update({'upper_arm.R': hold(3, (1.0, 0, .2)), 'forearm.R': hold(3, (2.0, 0, 0)), 'hand.R': hold(3, (-.5, 0, 0)),
                               'upper_arm.L': hold(3, (.7, 0, -.1)), 'forearm.L': hold(3, (1.3, 0, .2)),
                               'chest': hold(3, (.2, 0, 0)), 'head': cyc(3, [(.05, .15, .05), (.05, .2, .1)])})
    bone_clip(arm, 'sit_think', r, SL, dur=3)

def make_human(rt, mats, style, s=1.0):
    arm = armature('rig', rt, human_bones(s))
    human_mesh(arm, s, mats, style)
    human_clips(arm)
    return arm

def M(name, c, r=.6, m=0, **k): return mat(name, c, m, r, **k)
SKIN = lambda c=0xe0b08f: M('Skin', c, .55)

def person_man(rt):
    make_human(rt, [SKIN(), M('ShirtTeal', TEAL, .7), M('PantsNavy', 0x2d3440, .75), M('Shoes', 0x1b1b1d, .45), M('Hair', 0x2a211c, .7), M('Eyes', 0x111111, .2)], {})
def person_woman(rt):
    make_human(rt, [SKIN(0xeac0a0), M('TopCream', 0xf1eee8, .75), M('Jeans', 0x5f6f8a, .8), M('ShoesWhite', 0xf2f2f0, .5), M('Hair', 0x3a2619, .7), M('Eyes', 0x111111, .2)], {'hair': 'long', 'short_sleeve': True}, s=.95)
def person_child(rt):
    make_human(rt, [SKIN(0xeec2a2), M('ShirtYellow', 0xf2c14e, .7), M('ShortsRed', 0xc8423b, .75), M('ShoesBlue', 0x2b6cb0, .5), M('Hair', 0x24190f, .7), M('Eyes', 0x111111, .2)], {'head': 1.3, 'short_sleeve': True, 'bare_legs': True}, s=.68)
def office_worker(rt):
    make_human(rt, [SKIN(0xd9a988), M('ShirtWhite', 0xf3f4f6, .65), M('SuitPants', 0x22252b, .7), M('Shoes', 0x1b1b1d, .4), M('Hair', 0x161210, .7), M('Eyes', 0x111111, .2), M('Tie', 0x2b4c7e, .5)], {'tie': True, 'nametag': True})
def mannequin(rt):
    W = mat('MannequinWood', 0xffffff, 0, .45, tex='wood_oak_col.jpg', ntex='wood_oak_nrm.jpg', nstr=.4)
    make_human(rt, [W] * 6, {'mannequin': True})
def silhouette(rt):
    K = M('Silhouette', 0x0b0b0d, .9)
    make_human(rt, [K] * 7, {'hair': 'short'})
def philosopher(rt):
    make_human(rt, [SKIN(0xd8a582), M('Robe', 0xece6d8, .85), M('Robe', 0xece6d8, .85), M('Sandals', 0x6b4a2e, .7), M('HairGray', 0xb9b6b0, .8), M('Eyes', 0x111111, .2), M('RobeDrape', 0xe2d9c6, .85)], {'beard': True, 'tunic': True, 'bare_legs': True})

# ------------------------------------------------------------ quadrupeds (cat, dog)
def quad_rig(rt, L=1.0, H=1.0, tail=(.08, .07, .09)):
    """L/H scale a cat-sized frame (.45m long body, legs .22m). front = -Y"""
    def P(x, y, z): return (x * L if False else x * H, y * L, z * H)
    hz = .23
    b = [('hips', P(0, .13, hz), P(0, .02, hz + .005), None), ('chest', P(0, .02, hz + .005), P(0, -.12, hz + .01), 'hips'),
         ('neck', P(0, -.12, hz + .01), P(0, -.16, hz + .08), 'chest'), ('head', P(0, -.16, hz + .08), P(0, -.25, hz + .085), 'neck')]
    for side, sx in (('L', 1), ('R', -1)):
        b += [(f'front_upper.{side}', P(.045 * sx, -.1, hz - .01), P(.045 * sx, -.095, .11), 'chest'),
              (f'front_lower.{side}', P(.045 * sx, -.095, .11), P(.045 * sx, -.105, .0), f'front_upper.{side}'),
              (f'back_upper.{side}', P(.045 * sx, .12, hz - .01), P(.045 * sx, .14, .11), 'hips'),
              (f'back_lower.{side}', P(.045 * sx, .14, .11), P(.045 * sx, .12, .0), f'back_upper.{side}')]
    t0 = Vector(P(0, .14, hz + .02)); prev = 'hips'
    dirs = [Vector((0, 1, .6)), Vector((0, .6, 1)), Vector((0, .2, 1))]
    for i, (ln, d) in enumerate(zip(tail, dirs)):
        t1 = t0 + d.normalized() * ln * H
        b.append((f'tail{i + 1}', tuple(t0), tuple(t1), prev)); prev = f'tail{i + 1}'; t0 = t1
    return armature('rig', rt, b), P

def quad_clips(arm, wag_fast=False):
    Z = (0, 0, 0)
    tw = .25 if wag_fast else 1.5
    tail = {f'tail{i}': cyc(tw * 2, [(0, 0, .25 * i * (1.5 if wag_fast else 1)), (0, 0, -.25 * i * (1.5 if wag_fast else 1))]) for i in (1, 2, 3)}
    r = dict(tail); r.update({'chest': cyc(3, [Z, (.02, 0, 0)]), 'head': cyc(6, [Z, (0, 0, .25), Z, (.1, 0, -.2)])})
    for k in tail: r[k] = [(t * (6 / (tw * 2)) if False else t, v) for (t, v) in tail[k]]
    bone_clip(arm, 'idle', r, dur=tw * 2)
    d = .8
    def leg(a): return cyc(d, [(a, 0, 0), (0, 0, 0), (-a, 0, 0), (0, 0, 0)])
    def knee(ph, a):
        k = [(0, 0, 0), (-a, 0, 0), (0, 0, 0), (0, 0, 0)]
        k = k[ph:] + k[:ph]; return cyc(d, k)
    r = {'front_upper.L': leg(.4), 'back_upper.R': leg(.4), 'front_upper.R': leg(-.4), 'back_upper.L': leg(-.4),
         'front_lower.L': knee(0, .5), 'back_lower.R': knee(0, -.5), 'front_lower.R': knee(2, .5), 'back_lower.L': knee(2, -.5),
         'head': cyc(d / 2, [(.04, 0, 0), (-.03, 0, 0)]),
         'tail1': cyc(d, [(0, 0, .15), (0, 0, -.15)]), 'tail2': cyc(d, [(0, 0, .2), (0, 0, -.2)]), 'tail3': cyc(d, [(0, 0, .25), (0, 0, -.25)])}
    bone_clip(arm, 'walk', r, {'hips': cyc(d / 2, [(0, 0, 0), (0, .006, 0)])}, dur=d)
    r = {f'tail{i}': cyc(.4, [(0, 0, .5 * i / 2 + .2), (0, 0, -(.5 * i / 2 + .2))]) for i in (1, 2, 3)}
    r['hips'] = cyc(.4, [(0, .05, 0), (0, -.05, 0)])
    bone_clip(arm, 'wag', r, dur=.4)

def quad_mesh(arm, P, mats, kind):
    sk = Skin(); hz = .23
    f = (lambda c: min(1, max(0, (.13 - c.y / 1) / .25)))
    H = P(0, 0, 1)[2]
    blend = ('chest', lambda c: min(1, max(0, (P(0, .1, 0)[1] - c.y) / (P(0, .2, 0)[1] + 1e-6))))
    sk.capsule(P(0, .13, hz), P(0, -.1, hz + .01), .075 * H, .072 * H, 'hips', 0, blend=blend)
    sk.capsule(P(0, -.11, hz + .02), P(0, -.16, hz + .08), .045 * H, .04 * H, 'neck', 0)
    hd = .062 if kind == 'cat' else .068
    sk.sphere(P(0, -.18, hz + .1), hd * H, 'head', 0, (1.05, 1.0, .92))
    if kind == 'cat':
        sk.sphere(P(0, -.235, hz + .085), .03 * H, 'head', 1, (1.2, .8, .8))
        for sx in (-1, 1):
            sk.lathe([(.022, 0), (0.001, .045)], P(sx * .035, -.17, hz + .145), 'head', 0, n=4, scale=(1, .5))
            sk.sphere(P(sx * .024, -.232, hz + .113), .009 * H, 'head', 2, seg=8, ring=6)
        sk.sphere(P(0, -.258, hz + .09), .007 * H, 'head', 3, seg=8, ring=6)
    else:
        sk.capsule(P(0, -.21, hz + .085), P(0, -.27, hz + .075), .032 * H, .028 * H, 'head', 1)
        sk.sphere(P(0, -.28, hz + .08), .013 * H, 'head', 3, seg=10, ring=6)
        for sx in (-1, 1):
            sk.sphere(P(sx * .055, -.165, hz + .095), .03 * H, 'head', 1, (.45, .9, 1.6))
            sk.sphere(P(sx * .026, -.225, hz + .115), .009 * H, 'head', 2, seg=8, ring=6)
    for side, sx in (('L', 1), ('R', -1)):
        sk.capsule(P(.045 * sx, -.1, hz - .02), P(.045 * sx, -.095, .11), .028 * H, .021 * H, f'front_upper.{side}', 0)
        sk.capsule(P(.045 * sx, -.095, .11), P(.045 * sx, -.105, .015), .02 * H, .018 * H, f'front_lower.{side}', 0)
        sk.sphere(P(.045 * sx, -.11, .014), .021 * H, f'front_lower.{side}', 1, (1, 1.3, .7))
        sk.capsule(P(.045 * sx, .12, hz - .02), P(.045 * sx, .14, .11), .036 * H, .024 * H, f'back_upper.{side}', 0)
        sk.capsule(P(.045 * sx, .14, .11), P(.045 * sx, .12, .015), .02 * H, .018 * H, f'back_lower.{side}', 0)
        sk.sphere(P(.045 * sx, .11, .014), .021 * H, f'back_lower.{side}', 1, (1, 1.3, .7))
    pts = [Vector(b.head_local) for b in arm.data.bones if b.name.startswith('tail')] + [Vector(arm.data.bones['tail3'].tail_local)]
    tr = .02 if kind == 'cat' else .022
    for i in range(3):
        sk.capsule(pts[i], pts[i + 1], tr * H * (1 - i * .15), tr * H * (1 - (i + 1) * .15), f'tail{i + 1}', 0 if i < 2 or kind == 'dog' else 1)
    sk.done('body', mats, arm)

def cat(rt):
    arm, P = quad_rig(rt, 1, 1)
    quad_mesh(arm, P, [M('CatFur', 0x2b2b2e, .8), M('CatWhite', 0xf0eee9, .8), M('CatEyes', 0xc9b236, .2, emit=0x6a5c10, emit_s=.5), M('CatNose', 0xd98a8a, .5)], 'cat')
    quad_clips(arm)
def dog(rt):
    arm, P = quad_rig(rt, 1.75, 1.6, tail=(.07, .06, .06))
    quad_mesh(arm, P, [M('DogFur', 0xc8935a, .85), M('DogLight', 0xf1e2c8, .85), M('Eyes', 0x111111, .2), M('DogNose', 0x1a1a1a, .4)], 'dog')
    quad_clips(arm, wag_fast=True)

# ------------------------------------------------------------ bird (sparrow-ish): idle peck / fly flap
def bird(rt):
    b = [('body', (0, .03, .07), (0, -.03, .08), None), ('head', (0, -.03, .08), (0, -.07, .12), 'body'),
         ('wing.L', (.025, 0, .09), (.09, .02, .09), 'body'), ('wing.R', (-.025, 0, .09), (-.09, .02, .09), 'body'),
         ('tail', (0, .03, .07), (0, .08, .085), 'body')]
    arm = armature('rig', rt, b)
    sk = Skin()
    sk.sphere((0, 0, .075), .035, 'body', 0, (1.0, 1.35, 1.0))
    sk.sphere((0, .005, .065), .03, 'body', 1, (.95, 1.2, .8))
    sk.sphere((0, -.045, .11), .024, 'head', 0)
    sk.lathe([(.008, 0), (0.0005, .02)], (0, -.065, .108), 'head', 2, n=8)
    for sx in (-1, 1): sk.sphere((sx * .016, -.058, .117), .004, 'head', 3, seg=8, ring=6)
    for side, sx in (('L', 1), ('R', -1)):
        sk.sphere((sx * .055, .01, .09), .04, f'wing.{side}', 4, (1.0, .55, .14))
        sk.capsule((sx * .012, .01, .045), (sx * .014, .005, .0), .003, .003, 'body', 2, seg=6, ring=4)
    sk.sphere((0, .075, .085), .03, 'tail', 4, (.45, 1.1, .12))
    bodyob = sk.done('body', [M('BirdBrown', 0x8a5a36, .8), M('BirdBelly', 0xe8dcc6, .85), M('Beak', 0xe0a23a, .5), M('Eyes', 0x111111, .2), M('BirdWing', 0x5e3c24, .8)], arm)
    bone_clip(arm, 'idle', {'head': [(0, (0, 0, 0)), (.4, (0, 0, .4)), (.8, (0, 0, .4)), (1.0, (-.6, 0, 0)), (1.2, (0, 0, 0)), (2, (0, 0, -.3)), (2.4, (0, 0, 0))],
                            'tail': cyc(2.4, [(0, 0, 0), (.3, 0, 0)])}, dur=2.4)
    bone_clip(arm, 'fly', {'wing.L': cyc(.3, [(0, 0, .9), (0, 0, -.7)]), 'wing.R': cyc(.3, [(0, 0, -.9), (0, 0, .7)]),
                           'tail': cyc(.3, [(.1, 0, 0), (-.1, 0, 0)])}, {'body': cyc(.3, [(0, .005, 0), (0, -.005, 0)])}, dur=.3)

# ------------------------------------------------------------ fish: swim
def fish(rt):
    b = [('body', (0, -.06, .05), (0, .02, .05), None), ('tail1', (0, .02, .05), (0, .08, .05), 'body'), ('tail2', (0, .08, .05), (0, .13, .05), 'tail1')]
    arm = armature('rig', rt, b)
    sk = Skin()
    blend = ('tail1', lambda c: min(1, max(0, (c.y - .0) / .06)))
    sk.sphere((0, 0, .05), .045, 'body', 0, (.45, 2.0, 1.0), blend=blend)
    sk.sphere((0, .12, .05), .035, 'tail2', 1, (.15, .8, 1.3))
    sk.sphere((0, -.01, .1), .025, 'body', 1, (.12, 1.2, .6))
    for sx in (-1, 1): sk.sphere((sx * .016, -.06, .06), .006, 'body', 2, seg=8, ring=6)
    sk.done('body', [M('FishOrange', 0xf08a24, .35, coat=.6), M('FishFin', 0xf6c08a, .5, alpha=.85), M('Eyes', 0x111111, .2)], arm)
    bone_clip(arm, 'swim', {'body': cyc(.8, [(0, 0, .08), (0, 0, -.08)]), 'tail1': cyc(.8, [(0, 0, -.3), (0, 0, .3)]), 'tail2': cyc(.8, [(0, 0, -.5), (0, 0, .5)])}, dur=.8)

ASSETS = {'ka_person_man': person_man, 'ka_person_woman': person_woman, 'ka_person_child': person_child,
          'ka_office_worker': office_worker, 'ka_mannequin': mannequin, 'ka_silhouette': silhouette, 'ka_philosopher': philosopher,
          'ka_cat': cat, 'ka_dog': dog, 'ka_bird': bird, 'ka_fish': fish}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
