# Musinsa Stock Finder

무신사 상품 URL(또는 상품번호)과 오프라인 매장번호(shopNo)로
`https://pdp-web.musinsa.com/pdp/goods?goodsNo={상품번호}&shopNo={매장번호}` 재고조회 페이지를 여는 설치형 웹앱(PWA).
서버·DB·로그인 없음. 갤럭시 크롬에서 "앱 설치" 후 사용.

## 파일 구조
| 파일 | 역할 |
|---|---|
| `index.html` | 화면 + 동작 (입력, 매장 선택, 결과, 복사/바로가기, 공유 수신) |
| `core.js` | 상품번호 추출 `extractGoodsNo`, URL 생성 `buildStockUrl`, **기본 매장 목록 `DEFAULT_STORES`** |
| `manifest.webmanifest` | 앱 이름/아이콘, 안드로이드 **공유 대상(share_target)** 등록 |
| `sw.js` | 설치·오프라인 실행용 서비스워커 |
| `tests/` | `node tests/core.test.js` (로직 25개), `node tests/e2e.test.js` (갤럭시 화면 18개) |

## 매장 추가/수정
- 모두에게 기본으로: `core.js` 의 `DEFAULT_STORES` 에 `{ name: '홍대', shopNo: '00' }` 추가.
- 내 폰에서만: 앱의 **+ 매장 추가** 버튼 (폰에 저장됨, 목록에서 삭제 가능).

## 배포 (HTTPS 필요 – 설치/공유 기능 조건)
### A. Netlify Drop (가장 쉬움, 5분)
1. PC에서 https://app.netlify.com/drop 접속 → 무료 가입/로그인
2. 이 폴더(`musinsa-stock-finder`)를 통째로 끌어다 놓기
3. 생성된 `https://xxxx.netlify.app` 주소를 폰으로 보내기

### B. GitHub Pages
1. 새 **public** 저장소에 이 폴더 파일들을 올림
2. Settings → Pages → Branch: `main` / root → Save
3. `https://아이디.github.io/저장소명/` 사용

## 갤럭시에 설치
1. 배포 주소를 **크롬**으로 열기 (삼성 인터넷도 가능: 메뉴 → 페이지 추가 → 홈 화면)
2. 크롬 ⋮ 메뉴 → **앱 설치** (또는 화면 하단 "📲 홈 화면에 앱 설치")
3. 홈 화면의 Stock Finder 아이콘으로 실행

## 사용
- 무신사 앱 상품 화면 → **공유** → 목록에서 **Stock Finder** → 자동으로 상품번호 추출·URL 생성
  (설치 후 공유 목록에 나타나기까지 몇 분 걸릴 수 있음)
- 또는 URL 복사 → 앱에서 **붙여넣기**, 또는 숫자 직접 입력

## 알려진 한계
- 단축 링크(상품번호가 주소에 없는 링크)는 서버 없이 풀 수 없어 오류 안내를 띄움 → 브라우저에서 연 뒤 전체 주소 복사.
- 재고조회 페이지는 무신사가 언제든 주소 형식을 바꿀 수 있음. 바뀌면 `core.js` 의 `STOCK_BASE`/`buildStockUrl` 만 수정.
