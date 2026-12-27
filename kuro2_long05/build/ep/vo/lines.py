# KURO2 long05 — lines come from ../../../lines_v3.txt ('#' = chapter header)
# spoken text (numbers in Hangul) and subtitle text (digits) must have the same number of space tokens
import os, re
V = 'tc_654c83085fa2797667b1c590'  # 유성 (Yuseong)
TEMPO = 1.07
GAP = 0.16
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '..', 'lines_v3.txt')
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
NATIVE = {'6월': '유월', '10월': '시월'}
WORDS = {'KDI': '케이디아이', 'IT': '아이티', 'AI': '에이아이', 'ATM': '에이티엠', 'MIT': '엠아이티', '챗GPT': '챗지피티'}
def speak(s):
    toks = []
    for t in s.split():
        if t == '1만': t = '만'
        for k, v in NATIVE.items(): t = t.replace(k, v)
        for k, v in WORDS.items():
            if t.startswith(k): t = v + t[len(k):]
        t = t.replace('%', '퍼센트')
        t = re.sub(r'(?<=\d),(?=\d)', '', t)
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
for k in ('h05','h09','a07','a09','b08','b13','b16','b17','c04','c08','c12','c20','d07','d09','d14','d17','d20','d24','g06','g11','g19','e04','e08','z04','z06'): BEAT[k] = max(BEAT.get(k, 0), .7)
for k in ('b16','b17','z08'): BEAT[k] = 1.1
MOOD = {}   # id -> (preset, intensity, tempo)
for k in ('a13','a16','a18'): MOOD[k] = ('toneup', .7, 1.03)
for k in ('c13','c14','c15','c16','c17','c18','c19','c20','g10','g16'): MOOD[k] = ('tonedown', .6, 1.0)
MOOD['b16'] = ('tonedown', .9, .94)
for k in ('z04','z05','z06','z07'): MOOD[k] = ('tonedown', .6, .97)
MOOD['z08'] = ('tonedown', .8, .94)
for x in L: x[3:6] = MOOD.get(x[0], ('normal', 1.0, 1.0))
L = [tuple(x) for x in L]
if __name__ == '__main__':
    for x in L:
        if x[0] in SUB: print(x[0], x[2])
    print(len(L), 'lines', sum(len(x[2]) for x in L), 'chars', 'chapters', CH)
