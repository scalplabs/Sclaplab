V = 'tc_663c68c34652f4195ddea850'
TEMPO = 1.1
GAP = 0.16
BEAT = {'p03': .3, 'p04': 1.2, 'p05': .25, 'p06': .55, 'p07': .3, 'p08': .45, 'p09': .6}
# spoken text and subtitle text must have the same number of space tokens
_T = [
 ('이런 자리에서, 손 안 드는 사람 꼭 있죠.', None),
 ('물어보면 이렇게 답하죠. 난 원래 이런 거 못 해.', None),
 ('타고난 거라고요.', None),
 ('그런데 이 이름표, 언제부터 붙어 있었을까요?', None),
 ('처음부터 있던 게 아니라, 어느 날 밤 내가 직접 쓴 거라면요?', None),
 ('사르트르는 종이칼을 예로 듭니다. 종이칼은, 만들어지기 전에 무엇에 쓸지가 먼저 정해져 있죠.', None),
 ('사람은 반대라고 했습니다. 먼저 존재하고, 무엇이 될지는 그다음에 스스로 만든다고요.', None),
 ('그러니 원래라는 말은, 어쩌면 그날 이후로의 다른 이름일지도 모릅니다.',
  "그러니 '원래'라는 말은, 어쩌면 '그날 이후로'의 다른 이름일지도 모릅니다."),
 ('이 이름표, 처음부터 붙어 있었나요?', None),
]
L = [(f'p{i+1:02d}', V, t, 'tonedown' if i >= 8 else 'normal', 1.0, 1.0) for i, (t, s) in enumerate(_T)]
SUB = {f'p{i+1:02d}': s for i, (t, s) in enumerate(_T) if s}
for i,(t,s) in enumerate(_T):
    if s: assert len(t.split())==len(s.split()),(i+1,len(t.split()),len(s.split()))
