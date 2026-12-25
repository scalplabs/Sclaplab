# KURO2 long04 — lines come from ../../../lines_v2.txt ('#' = chapter header)
# spoken text (numbers in Hangul) and subtitle text (digits) must have the same number of space tokens
import os, re
V = 'tc_663c68c34652f4195ddea850'
TEMPO = 1.07
GAP = 0.16
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', 'lines_v2.txt')
D = '영일이삼사오육칠팔구'
def sino(n):
    n = int(n)
    if n == 0: return '영'
    out = ''
    for unit, name in ((10**8, '억'), (10**4, '만')):
        if n >= unit:
            q = n // unit; out += ('' if q == 1 and name == '만' else sino(q)) + name; n %= unit
    for unit, name in ((1000, '천'), (100, '백'), (10, '십')):
        if n >= unit:
            q = n // unit; out += ('' if q == 1 else D[q]) + name; n %= unit
    if n: out += D[n]
    return out
NATIVE = {'6월': '유월'}
WORDS = {'KDI': '케이디아이', 'IT': '아이티', 'AI': '에이아이', 'ATM': '에이티엠', 'MIT': '엠아이티', '챗GPT': '챗지피티'}
def speak(s):
    toks = []
    for t in s.split():
        for k, v in NATIVE.items(): t = t.replace(k, v)
        for k, v in WORDS.items():
            if t.startswith(k): t = v + t[len(k):]
        t = t.replace('%', '퍼센트')
        t = re.sub(r'(?<=\d),(?=\d)', '', t)
        t = t.replace('15곳', '열다섯곳')
        t = re.sub(r'(\d+)\.(\d+)', lambda m: sino(m[1])+'점'+''.join('영일이삼사오육칠팔구'[int(c)] for c in m[2]), t)
        t = re.sub(r'\d+', lambda m: sino(m.group()), t)
        toks.append(t)
    return ' '.join(toks)
L, SUB, CH, BEAT = [], {}, {}, {}
chap = None
for raw in open(SRC, encoding='utf-8'):
    raw = raw.strip()
    if not raw: continue
    if raw.startswith('#'): chap = raw[1:].strip(); continue
    i, raw = raw.split('|', 1)
    sp = speak(raw)
    assert len(sp.split()) == len(raw.split()), (i, sp, raw)
    if chap is not None: CH[i] = chap; chap = None; BEAT[i] = 2.0
    elif raw.endswith('까요?'): BEAT[i] = .45
    if sp != raw: SUB[i] = raw
    L.append([i, V, sp, 'normal', 1.0, 1.0])
BEAT.pop('p001', None)
for k in ('h03','h06','a08','a14','a20','b05','b11','c05','c12','c15','d03','d06','e02','e08','z03','z05'): BEAT[k] = max(BEAT.get(k, 0), .7)
for x in L[-1:]: x[3] = 'tonedown'
L = [tuple(x) for x in L]
if __name__ == '__main__':
    for x in L:
        if x[0] in SUB: print(x[0], x[2])
    print(len(L), 'lines', sum(len(x[2]) for x in L), 'chars', 'chapters', CH)
