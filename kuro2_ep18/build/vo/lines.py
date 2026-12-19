V = 'tc_663c68c34652f4195ddea850'   # series voice (ssfm-v30)
TEMPO = 1.1
GAP = 0.16
BEAT = {'p02': .6, 'p03': .45, 'p04': .45, 'p05': .55, 'p06': .45, 'p07': .7, 'p08': .55, 'p09': .45, 'p10': .7}
# spoken text and subtitle text must have the same number of space tokens
_T = [
 ('르상티망이라는 단어를 아시나요?', None),
 ('닿을 수 없는 누군가를 보며, 그건 원래 별로라고 속으로 깎아내리는 마음을 뜻합니다.', None),
 ('잘나가는 친구 소식에 새어 나온 짧은 한숨, 부자들 이야기에 괜히 덧붙이던 한마디.', None),
 ('그 한숨 속에는 그때의 부러움과 초라함, 그리고 닿지 못한 우리가 담겨 있습니다.', None),
 ('니체는 이것을, 이길 수 없는 사람이 상대를 나쁘게 만들어 버티는 방식이라고 했습니다.', None),
 ('르상티망은 결국 남이 아니라, 나를 향한 실망입니다.', None),
 ('솔직히 저도 가끔은 누군가의 성공을 진심으로 축하하지 못합니다. 요즘은 저만 제자리인 것 같아서요.', None),
 ('그래도 깎아내린 그 마음이, 사실 제가 가장 원하던 걸 가리키고 있다는 걸 압니다.', None),
 ('그래서 부러움이 올라올 때, 욕하기 전에 한 번 더 솔직해지고 싶습니다.', None),
 ('지금 당신이 깎아내린 그것도, 어쩌면 당신이 가장 원하는 것일 테니까요.', None),
]
L = [(f'p{i+1:02d}', V, t, 'normal', 1.0, 1.0) for i, (t, s) in enumerate(_T)]
SUB = {f'p{i+1:02d}': s for i, (t, s) in enumerate(_T) if s}
for i,(t,s) in enumerate(_T):
    if s: assert len(t.split())==len(s.split()),(i+1,len(t.split()),len(s.split()))
