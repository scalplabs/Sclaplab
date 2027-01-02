# ka_person3_man_tattoo

20대 남자 모델. 얼굴은 어떤 사람도 따라 하지 않은 새 얼굴이고, 문신 도안은 전부 코드로 그린 창작이다 (글자, 실제 단체 표식 없음). AI 이미지 생성은 쓰지 않았다.

- `glb/ka_person3_man_tattoo.glb`: 게임, 웹, 영상용. 머리카락은 띠로 되어 있음.
- `.blend` (kuro-assets/people, 저장소에는 없음): 머리카락 한 올씩.
- 뼈 56개 이름과 동작 45개 이름은 `ka_person3_man`과 같다.

## 만드는 순서
```
. ./env.sh
python tcloth.py rest && python tcloth.py sim   # 바지
python thair.py                                 # 머리카락
python compose.py 4096                          # 피부와 문신 그림
BAKE=1 python view.py look.jpg 560x620 10 idle@0 'F0,-.95,0,0,0,0,75'
python tbuild.py                                # GLB
python tfilm.py blend out.blend
```

## 파일
| 파일 | 하는 일 |
|---|---|
| tbody, tmesh | 체격, 얼굴, 목 잇기, 근육 굴곡 |
| thair | 짧은 머리와 앞머리 가닥 |
| ink, ink2, tpaint, compose | 도안, 몸에 펼쳐 얹기, 피부색과 합치기 |
| tcloth, tbuild | 새틴 바지, 목걸이, 살 움직임, 표정, GLB |
| sneaker | 운동화 |
| tfilm, view, fv | 사진과 영상 |

## 출처
- 머리 형태: GNM Head (Apache 2.0, `../person3/licenses`)
- 몸: MakeHuman 기본 메시와 타깃 (CC0)
- 걷기, 달리기 등 움직임: CMU Motion Capture Database

## 입, 눈꺼풀, 팔짱
- `facefix.py`: 이를 한 줄로 잇고, 입안을 채우고, 눈꺼풀이 끝까지 닫히게 한다. `mouthview.py`로 가까이서 확인.
- `arms.py`: 팔짱 낀 손 자세를 몸에 맞춰 풀어 `arms.npz`로 저장. 몸 비율을 바꾸면 다시 실행.
