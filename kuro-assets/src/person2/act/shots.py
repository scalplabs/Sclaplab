"""every shot: key, person file, clip, T0, T1, caption, close-up camera(s)"""
BODY = 'body:368x1080:{d}:{z}:48:hips:0,{y},0'
def body(d='-.35,.05,1', z=4.6, y=-.03): return BODY.format(d=d, z=z, y=y)
def wide(z=3.4, y=.02, d='-.25,.05,1'): return f'body:868x620:{d}:{z}:48:hips:0,{y},0'
W2 = '868x456'
def close(d, z, bone, of='0,0,0', le=50, n='hand', wh='496x1080'): return f'{n}:{wh}:{d}:{z}:{le}:{bone}:{of}'
def small(c, k=.82):
    q = c.split(':'); w, h = map(int, q[1].split('x')); q[1] = c.split(':')[1] if q[0] == 'body' else f'{int(w * k)}x{int(h * k)}'; return ':'.join(q)
S = [
 ('phone', 'suit_act', 'act_phone', .2, 11.8, '스마트폰 하기', [body(), close('.35,.75,-.25', .46, 'f_middle1.R', '.02,.02,0', wh='496x540'), close('-.55,.05,1', 1.45, 'head+hand.R', le=60, n='face', wh='496x540')]),
 ('neck', 'ajeossi', 'act_warm_neck', .9, 4.5, '준비운동: 목', [body(z=4.7), close('-.3,.05,1', 1.25, 'head+neck')]),
 ('shoulder', 'ajeossi', 'act_warm_neck', 4.8, 7.7, '준비운동: 어깨', [body(z=4.9).replace('hips:0,','hips:.03,'), close('-.25,.12,1', 2.0, 'chest', '0,.06,0')]),
 ('wrist', 'ajeossi', 'act_warm_wrist', 1.1, 3.9, '준비운동: 손목', [body(z=5.1).replace('hips:0,','hips:.05,'), close('-.45,.35,1', .72, 'f_middle1.R', '-.01,.02,0')]),
 ('finger', 'ajeossi', 'act_warm_wrist', 4.6, 7.4, '준비운동: 손가락', [body(z=5.1).replace('hips:0,','hips:.05,'), close('-.45,.35,1', .66, 'f_middle1.R', '-.005,.03,0')]),
 ('arms', 'ajeossi', 'act_warm_arms', 1.4, 5.4, '준비운동: 팔', [wide(3.9, .0), close('-.7,.15,1', 1.7, 'chest+upper_arm.R', '0,.06,.05', wh=W2)]),
 ('side', 'ajeossi', 'act_warm_side', .4, 5.0, '준비운동: 옆구리', [wide(4.9, .16), close('.1,.05,1', 1.9, 'chest', '0,.10,0', wh=W2)]),
 ('twist', 'ajeossi', 'act_warm_twist', .5, 4.3, '준비운동: 허리', [wide(4.0, .0), close('-.4,.15,1', 1.8, 'chest', '0,0,0', wh=W2)]),
 ('squat', 'ajeossi', 'act_warm_squat', .3, 3.4, '준비운동: 무릎', [body('-.6,.05,1', 5.0), close('-1,.12,.7', 1.9, 'shin.L+shin.R+hips', '0,-.05,0')]),
 ('ankle', 'ajeossi', 'act_warm_ankle', .7, 4.3, '준비운동: 발목', [body(z=5.0).replace('hips:0,','hips:.03,'), close('-.75,.28,1', 1.35, 'foot.R', '.04,.10,.03')]),
 ('coffee', 'security_guard_act', 'act_coffee', .8, 7.6, '커피 마시기', [body(z=4.8), close('-.55,.06,1', 1.25, 'hand.R+head', '0,.0,.02')]),
 ('count', 'science_teacher', 'act_count', .7, 7.4, '손가락 꼽아 세기', [body(z=4.9), close('1,.28,.12', .60, 'f_middle1.R', '0,.0,0', wh='496x540'), close('-.55,.05,1', 1.45, 'head+hand.R', le=60, n='face', wh='496x540')]),
 ('rps', 'kid_boy', 'act_rps', .5, 6.4, '가위바위보', [body(z=3.6), close('-.75,.40,1', .66, 'f_middle1.R', '.03,.02,.02', wh='496x540'), close('-.3,.05,1', 1.35, 'head+chest', '0,.06,0', le=60, n='face', wh='496x540')]),
]
if __name__ == '__main__':
    import sys, subprocess, os
    mode = sys.argv[1]; want = sys.argv[2].split(',')
    for k, p, c, a, b, cap, cams in S:
        if k not in want and want != ['all']: continue
        out = f'o/{"T" if mode == "test" else "V"}/{k}'; step = max(1, round((b - a) * 30 / 5)) if mode == 'test' else 1
        env = dict(os.environ, FPS_='30' if mode == 'test' else '24'); r = subprocess.run([sys.executable, 'act/scene.py', f'p9/{p}.glb', c, out, str(a), str(b), '10' if mode == 'test' else '6', ';'.join(cams if mode == 'test' else [small(c) for c in cams]), str(step)], env=env, capture_output=True, text=True); L = r.stdout.splitlines(); print(k, L[-1] if L and L[-1].startswith('done') else r.stdout[-300:] + r.stderr[-900:], flush=True)
