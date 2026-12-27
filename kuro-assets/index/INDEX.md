# KURO 에셋 카테고리 색인 / asset index

모델 **1943개**를 18개 카테고리로 나눴어요. 파일 위치(`glb/`, `preview/`)는 그대로라서 기존 장면 코드는 바뀌지 않아요.
**1943 assets** in 18 categories. Files stay in `glb/` and `preview/`, so existing scene paths keep working.

| 카테고리 | category | id | 개수 | page |
|---|---|---|---|---|
| 사람·캐릭터 | People & characters | `people` | 151 | [people.md](people.md) |
| 동물 | Animals | `animals` | 78 | [animals.md](animals.md) |
| 음식·음료·요리 | Food, drink & cooking | `food` | 97 | [food.md](food.md) |
| 집·가구·생활 | Home, furniture & daily life | `home` | 84 | [home.md](home.md) |
| 사무실·학교·공부 | Office, school & study | `office_school` | 74 | [office_school.md](office_school.md) |
| 한국 문화·전통 | Korean culture & heritage | `korean` | 56 | [korean.md](korean.md) |
| 탈것·건설 | Vehicles & construction | `vehicles` | 68 | [vehicles.md](vehicles.md) |
| 도시·거리·가게 | City, street & shopfronts | `city` | 48 | [city.md](city.md) |
| 건물·랜드마크 | Buildings & landmarks | `buildings` | 104 | [buildings.md](buildings.md) |
| 실내 세트·방 | Rooms & walk-in sets | `sets` | 512 | [sets.md](sets.md) |
| 여의도 | Yeouido city set | `yeouido` | 16 | [yeouido.md](yeouido.md) |
| 자연·날씨·우주 | Nature, weather & space | `nature` | 83 | [nature.md](nature.md) |
| 연출 효과·전환·인포그래픽 | FX, transitions & infographics | `fx` | 150 | [fx.md](fx.md) |
| 드라마·코미디·사건 | Drama, comedy & story props | `story` | 85 | [story.md](story.md) |
| 행사·놀이·스포츠·음악 | Events, play, sports & music | `fun` | 155 | [fun.md](fun.md) |
| 과학·기술·의료 | Science, tech & medical | `science` | 70 | [science.md](science.md) |
| 고퀄 일상 소품 | HD everyday hero props | `hero` | 102 | [hero.md](hero.md) |
| 기타 | Other | `misc` | 10 | [misc.md](misc.md) |

## 찾기 / finding an asset

- 사진으로 고르기: 카테고리 페이지의 미리보기 시트 (`index/sheets/<id>_N.jpg`).
- 폴더로 보기: `by_category/<id>/` (실제 파일 `glb/`를 가리키는 링크).
- 코드로 찾기: `index/assets.json` (name, category, glb, preview, size_m, clips, swappable).
- Browse visually with the sheets, by folder with `by_category/<id>/`, or in code with `index/assets.json`.

## KURO 장면에 넣기 / loading into a KURO scene

three.js (episode code): copy the GLB into the episode asset folder as before, then load and play a clip.

```js
import { KuroAssets } from './kuro_assets.js';            // kuro-assets/index/kuro_assets.js
const lib = await KuroAssets.open('../kuro-assets');      // folder that holds index/assets.json and glb/
lib.list('animals').map(a => a.name);                    // names in a category
const { scene, play } = await lib.load('ka_human_hq');   // GLTF scene + clip helper
scene.position.set(0, 0, -3); world.add(scene);
play('walk');                                           // loops; play('wave', { once: true }) holds the last frame
// in your render loop: lib.update(dt)
```

Blender (kuro2 renders):

```python
import sys; sys.path.insert(0, "kuro-assets/index")
import kuro_assets as ka
ka.list("yeouido")                          # names
ob = ka.load("ka_human_hq", loc=(0, 0, 0))     # imports the GLB, returns its root
ka.play(ob, "talk")                         # sets that clip as the active action
```

규칙: 단위는 미터, 원점은 바닥 중앙, 정면은 three.js +Z(카메라 쪽). 자세한 내용은 [README](../README.md)와 [CATALOG](../CATALOG.md).