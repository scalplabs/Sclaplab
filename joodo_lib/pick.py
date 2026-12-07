#!/usr/bin/env python3
"""joodo 연출 카탈로그에서 무작위(가중치) 레시피를 뽑는다.

  python3 pick.py                 # 레시피 1개 출력 (저장 안 함)
  python3 pick.py --save EP06     # 뽑고 history.json에 EP06으로 기록
  python3 pick.py --seed 7        # 재현 가능한 뽑기
  python3 pick.py --short         # 25-35초 숏용 (개수 축소)
  python3 pick.py --md            # catalog.json -> catalog.md 다시 생성

최근 3회 기록에 쓰인 항목은 가중치를 1/3로 낮춰 반복을 피한다.
banned 항목(예: 찢김 전환)은 절대 뽑지 않는다. always 항목은 항상 포함.
"""
import json, random, sys, os, argparse, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(HERE, 'catalog.json'), encoding='utf-8'))
HIST = os.path.join(HERE, 'history.json')
SHORT = {'body': 1, 'camera': 3, 'transition': 2, 'device': 4, 'text': 1, 'audio': 1}


def load_hist():
    return json.load(open(HIST, encoding='utf-8')) if os.path.exists(HIST) else []


def wpick(pool, k, rng):
    pool = list(pool); out = []
    while pool and len(out) < k:
        tot = sum(w for _, w in pool); r = rng.random() * tot
        for i, (it, w) in enumerate(pool):
            r -= w
            if r <= 0:
                out.append(it); pool.pop(i); break
    return out


def pick(args):
    rng = random.Random(args.seed)
    recent = {i for h in load_hist()[-3:] for i in h['ids']}
    recipe = {}
    for slot, cfg in CAT['slots'].items():
        k = SHORT.get(slot, cfg['pick']) if args.short else cfg['pick']
        items = [it for it in CAT['items'] if it['slot'] == slot and not it.get('banned')]
        always = [it for it in items if it.get('always')]
        rest = [(it, it['w'] / (3 if it['id'] in recent else 1)) for it in items if not it.get('always') and it['w'] > 0]
        recipe[slot] = always + wpick(rest, k - len(always) if always else k, rng)
    return recipe


def show(recipe, args):
    L = [f"# joodo 랜덤 레시피 ({'숏 25-35초' if args.short else '롱 80-110초'})", '']
    for slot, cfg in CAT['slots'].items():
        L.append(f"## {cfg['label']}")
        for it in recipe[slot]:
            L.append(f"- **{it['name']}** `{it['id']}` — {it['how']}" + (f"  (예: {it['ex']})" if it.get('ex') else '') + (f"  [KURO: {it['kuro']}]" if it.get('kuro') else '') + (f"  [용도: {it['for']}]" if it.get('for') else ''))
        L.append('')
    L.append('금지: ' + ', '.join(CAT['_meta']['banned_for_kuro']))
    return '\n'.join(L)


def build_md():
    m = CAT['_meta']; L = ['# joodo 연출 라이브러리 (catalog.json에서 자동 생성)', '', f"출처: {m['source']}", '', '## 측정 수치', '']
    for k, v in m['stats'].items():
        L.append(f'- {k}: {v}')
    L.append('')
    for slot, cfg in CAT['slots'].items():
        L += [f"## {cfg['label']} (`{slot}`, 레시피당 {cfg['pick']}개)", '', '| ID | 이름 | 방법 | 예시 | 가중치 |', '|---|---|---|---|---|']
        for it in CAT['items']:
            if it['slot'] != slot: continue
            name = it['name'] + (' ⛔' if it.get('banned') else '') + (' (항상)' if it.get('always') else '')
            how = it['how'] + (f" / KURO: {it['kuro']}" if it.get('kuro') else '') + (f" / 용도: {it['for']}" if it.get('for') else '')
            L.append(f"| `{it['id']}` | {name} | {how} | {it.get('ex', '')} | {it['w']} |")
        L.append('')
    L += ['## 사용법', '', '```', 'python3 /home/user/kuro2/joodo_lib/pick.py            # 뽑기', 'python3 /home/user/kuro2/joodo_lib/pick.py --short    # 숏', 'python3 /home/user/kuro2/joodo_lib/pick.py --save EP06 # 기록(다음 3회 반복 억제)', '```']
    open(os.path.join(HERE, 'catalog.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('catalog.md written')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int); ap.add_argument('--short', action='store_true')
    ap.add_argument('--save'); ap.add_argument('--md', action='store_true')
    a = ap.parse_args()
    if a.md:
        build_md(); sys.exit()
    r = pick(a); print(show(r, a))
    if a.save:
        h = load_hist(); h.append({'ep': a.save, 'date': datetime.date.today().isoformat(), 'short': a.short, 'ids': [it['id'] for v in r.values() for it in v]})
        json.dump(h, open(HIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'\n(saved as {a.save})')
