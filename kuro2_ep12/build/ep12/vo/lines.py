V = 'tc_663c68c34652f4195ddea850'   # series voice (ssfm-v30)
TEMPO = 1.1
GAP = 0.16
BEAT = {'p02': .4, 'p03': .45, 'p04': 1.2, 'p05': .7, 'p06': .5, 'p07': .6, 'p08': .35, 'p09': .4, 'p10': .45, 'p11': .65}
# spoken text and subtitle text must have the same number of space tokens
_T = [
 ('부모님이 당신 인생을 살아주지 않습니다.', None),
 ('공부 잘하는 아들, 안정적인 직장. 엄마는 친척들 앞에서 자랑하고, 나는 웃으며 고개를 끄덕이죠.', None),
 ('그러다 힘든 날엔 속으로 이렇게 말합니다. 엄마 때문에 이 길 온 거잖아.', None),
 ('그런데 엄마가 이렇게 말한다면요? 이제 너 하고 싶은 거 해.', None),
 ('막상, 하고 싶은 게 떠오르지 않습니다.', None),
 ('무서운 건 기대가 아니었어요. 기대가 사라지면 뭘 원하는지 모르는 나였죠.', None),
 ('천구백사십년대 파리, 사르트르에게 한 학생이 찾아왔습니다. 홀어머니 곁에 남을까, 전쟁에 나갈까.', '1940년대 파리, 사르트르에게 한 학생이 찾아왔습니다. 홀어머니 곁에 남을까, 전쟁에 나갈까.'),
 ('사르트르의 답은 이랬어요. 당신은 자유다. 그러니 선택하라.', None),
 ('어느 쪽이든, 남 탓으로 돌리는 순간 그건 자기기만이라고요.', None),
 ('그러니 같은 길을 가더라도, 엄마가 고른 길이 아니라 내가 고른 길이어야 합니다.', None),
 ('오늘은, 이 길을 계속 가는 이유를, 내 말로 한 줄 적어 볼까요?', None),
]
L = [(f'p{i+1:02d}', V, t, 'tonedown' if i >= 10 else 'normal', 1.0, 1.0) for i, (t, s) in enumerate(_T)]
SUB = {f'p{i+1:02d}': s for i, (t, s) in enumerate(_T) if s}
for i,(t,s) in enumerate(_T):
    if s: assert len(t.split())==len(s.split()),(i+1,len(t.split()),len(s.split()))
