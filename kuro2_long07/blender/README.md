# long07 블렌더 장면

- `hook.py`: 훅 장면(김밥 + 반도체)을 처음부터 만드는 스크립트. 1 단위 = 1cm.
- `python hook.py <wide|chip> <가로px> <샘플> <출력.png> [저장.blend]`
- 블렌더 파이썬 모듈(`pip install bpy`, 5.3.1, 파이썬 3.13)로 돌린다.
- `JILJU` 환경변수에 질주체 ttf 경로를 준다. (`kuro2_long05/thumb/fonts/jilju/Jilju-Regular.woff2`를 fontTools로 풀면 된다.)
- 나무 질감은 Poly Haven `wood_table_001`(CC0). 나머지는 전부 직접 모델링.
- `out/`의 `.blend`는 저장소에 넣지 않는다.
