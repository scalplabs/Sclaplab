V = 'tc_663c68c34652f4195ddea850'   # series voice (ssfm-v30)
TEMPO = 1.1
GAP = 0.16
BEAT = {'p02': .4, 'p03': .45, 'p04': 1.2, 'p05': .45, 'p06': .4, 'p07': .6, 'p08': .3, 'p09': .45, 'p10': .4, 'p11': .65}
# spoken text and subtitle text must have the same number of space tokens
_T = [
 ('착한 사람이 결국 손해 봅니다.', None),
 ('열 번 맞춰줘도, 한 번 거절하면 착한 척한 사람이 되거든요.', None),
 ('반대로 늘 늦고 말 험한 친구가, 사탕 하나를 건네면,', None),
 ('쟤 알고 보면 착해.', None),
 ('거절 한 번과 사탕 하나. 행동은 작은데, 판정은 정반대죠.', None),
 ('기대가 높으면 작은 실수가 크게 보이고, 기대가 낮으면 작은 친절이 반전처럼 보입니다. 기대 위반이죠.', None),
 ('아리스토텔레스는 이렇게 말했습니다. 제비 한 마리가 봄을 만들지는 않는다.', None),
 ('성품은 한 번의 행동이 아니라, 오래 반복된 습관이라고요.', None),
 ('그러니 그 한 번의 거절은 당신의 본모습이 아니고, 사탕 하나도 그 친구의 본모습이 아닙니다.', None),
 ('착함은 다 맞춰주는 게 아니라, 거절할 수 있으면서도 친절을 고르는 거죠.', None),
 ('오늘은, 착한 애라는 이름표 대신, 한 번은 솔직하게 거절해 볼까요?', None),
]
L = [(f'p{i+1:02d}', V, t, 'tonedown' if i >= 10 else 'normal', 1.0, 1.0) for i, (t, s) in enumerate(_T)]
SUB = {f'p{i+1:02d}': s for i, (t, s) in enumerate(_T) if s}
for i,(t,s) in enumerate(_T):
    if s: assert len(t.split())==len(s.split()),(i+1,len(t.split()),len(s.split()))
