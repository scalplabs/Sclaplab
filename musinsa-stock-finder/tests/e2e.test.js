// 실행: node tests/e2e.test.js  (로컬 서버를 띄워 갤럭시 화면으로 앱을 조작)
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const ROOT = path.join(__dirname, '..');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const resolveApi = require('../api/resolve.js');
const srv = http.createServer((q, s) => {
  if (q.url.startsWith('/api/resolve')) return resolveApi(q, s);
  let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
  fs.readFile(path.join(ROOT, p), (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); s.end(d); });
});
const SHOT = process.env.SHOT_DIR;
let pass = 0; const ok = (n) => { pass++; console.log('  ✓', n); };

srv.listen(0, async () => {
  const base = `http://localhost:${srv.address().port}/`;
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['Galaxy S9+'], locale: 'ko-KR' });
  await ctx.route(/musinsa\.com|msscdn\.net/, r => r.abort());   // 무신사에는 접속하지 않음
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(base);

  // 1. 공유 URL 붙여넣기
  await p.fill('#input', 'https://www.musinsa.com/products/5316786?af_referrer_uid=1726842541865-7548595048083073614&af_siteid=com.musinsa.store&source_caller=sdk');
  assert.match(await p.textContent('#status'), /상품번호 5316786/); ok('URL 붙여넣기 → "상품번호 5316786" 표시');
  assert.strictEqual(await p.isDisabled('#genBtn'), true); ok('매장 미선택 시 생성 버튼 비활성');

  // 3. 매장별 URL
  for (const [name, no] of [['잠실', '82'], ['강남', '55'], ['성수', '25']]) {
    await p.click(`.chip[data-shop="${no}"]`);
    await p.click('#genBtn');
    const url = `https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=${no}`;
    assert.strictEqual(await p.textContent('#rUrl'), url);
    assert.strictEqual(await p.getAttribute('#openBtn', 'href'), url);
    assert.match(await p.textContent('#rStore'), new RegExp(name));
    ok(`${name}(${no}) → ${url}`);
  }
  if (SHOT) await p.screenshot({ path: `${SHOT}/app-result.png`, fullPage: true });

  // 다른 매장 목록
  const others = await p.$$eval('#otherList a', as => as.map(a => a.href));
  assert.deepStrictEqual(others.sort(), ['55', '82', '25'].map(n => `https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=${n}`).sort()); ok('다른 매장 3곳 링크 동시 생성');

  // 바로가기: 새 탭으로 정확한 주소를 여는지 (무신사 접속은 차단된 상태로 요청 주소만 확인)
  const seen = []; ctx.on('request', r => seen.push(r.url()));
  const [popup] = await Promise.all([ctx.waitForEvent('page'), p.click('#openBtn')]);
  await popup.waitForTimeout(500);
  assert.ok(seen.includes('https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=25'), seen.join('\n'));
  await popup.close(); ok('"재고조회 열기" → 생성된 주소로 새 탭 이동');

  // 복사
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: base });
  await p.click('#copyBtn');
  assert.strictEqual(await p.evaluate(() => navigator.clipboard.readText()), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=25'); ok('URL 복사 → 클립보드 확인');

  // 매장 기억
  await p.reload();
  assert.strictEqual(await p.getAttribute('.chip[data-shop="25"]', 'aria-pressed'), 'true'); ok('새로고침 후 마지막 매장(성수) 기억');

  // 2. 숫자만 입력
  await p.fill('#input', '5727266'); await p.click('#genBtn');
  assert.strictEqual(await p.textContent('#rUrl'), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5727266&shopNo=25'); ok('숫자 5727266 입력 → URL 생성');

  // 결과 표시 중 매장 변경 → 즉시 반영
  await p.click('.chip[data-shop="82"]');
  assert.strictEqual(await p.textContent('#rUrl'), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5727266&shopNo=82'); ok('결과 화면에서 매장 변경 즉시 반영');

  // 오류
  for (const bad of ['abc', 'https://www.musinsa.com/brand/nike', '12']) {
    await p.fill('#input', bad);
    assert.match(await p.textContent('#status'), /⚠/); assert.strictEqual(await p.isDisabled('#genBtn'), true);
    assert.strictEqual(await p.isHidden('#result'), true);
  }
  ok('잘못된 입력 → 오류 메시지 + 버튼 비활성 + 결과 숨김');
  if (SHOT) await p.screenshot({ path: `${SHOT}/app-error.png` });

  // 매장 추가
  await p.click('.chip.add'); await p.fill('#addName', '홍대'); await p.fill('#addNo', '99'); await p.click('#addForm button');
  await p.fill('#input', '5316786'); await p.click('#genBtn');
  assert.strictEqual(await p.textContent('#rUrl'), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=99'); ok('매장 추가(홍대 99) 후 선택·URL 생성');
  await p.reload(); assert.ok(await p.$('.chip[data-shop="99"]')); ok('추가한 매장 유지');

  // 공유하기(Share Target)로 진입
  await p.goto(base + '?text=' + encodeURIComponent('[무신사] 자켓 https://www.musinsa.com/products/5316786?af_siteid=com.musinsa.store'));
  assert.strictEqual(await p.textContent('#rUrl'), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=99'); ok('무신사 앱 "공유"로 진입 → 자동 추출·자동 생성');

  // 무신사 앱 공유 = 단축 링크 (실제 링크를 서버 함수로 풀어서 확인)
  await p.goto(base + '?text=' + encodeURIComponent('https://musinsa.onelink.me/PvkC/a4yrcu1p'));
  await p.waitForFunction(() => document.getElementById('rUrl').textContent.includes('goodsNo='), null, { timeout: 15000 });
  assert.strictEqual(await p.textContent('#rUrl'), 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=99');
  assert.match(await p.textContent('#status'), /공유 링크 → 상품 주소로 변환/); ok('공유 단축 링크 musinsa.onelink.me/PvkC/a4yrcu1p → 5316786 자동 생성');
  if (SHOT) await p.screenshot({ path: `${SHOT}/app-share.png` });
  const bad = await (await p.request.get(base + 'api/resolve?url=' + encodeURIComponent('https://example.com/'))).json();
  assert.strictEqual(bad.ok, false); ok('서버 함수: 무신사 단축 링크 외 주소 거부');

  // PWA 설치 조건
  const sw = await p.evaluate(async () => { const r = await navigator.serviceWorker.ready; return !!r.active; });
  assert.ok(sw); ok('서비스워커 등록 (설치형 앱 조건)');
  const man = await (await p.request.get(base + 'manifest.webmanifest')).json();
  assert.strictEqual(man.display, 'standalone'); assert.ok(man.share_target); ok('manifest: standalone + share_target');

  assert.deepStrictEqual(errs, []); ok('JS 오류 없음');
  console.log(`\n${pass} passed`);
  await b.close(); srv.close();
});
