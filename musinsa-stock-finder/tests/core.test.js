const assert = require('assert');
const { extractGoodsNo, buildStockUrl, DEFAULT_STORES } = require('../core.js');
let pass = 0; const t = (name, fn) => { fn(); pass++; console.log('  ✓', name); };

console.log('[1] 공유 URL → 상품번호 추출');
t('요청서 예시 URL', () => assert.strictEqual(extractGoodsNo('https://www.musinsa.com/products/5316786?af_referrer_uid=1726842541865-7548595048083073614&af_siteid=com.musinsa.store&source_caller=sdk').goodsNo, '5316786'));
t('쿼리 없는 URL', () => assert.strictEqual(extractGoodsNo('https://www.musinsa.com/products/5316786').goodsNo, '5316786'));
t('앞뒤 공백/줄바꿈', () => assert.strictEqual(extractGoodsNo('  \nhttps://www.musinsa.com/products/5316786?x=1 \n').goodsNo, '5316786'));
t('공유 문구 안의 URL', () => assert.strictEqual(extractGoodsNo('[무신사] 엘무드 바움 블루종 자켓 https://www.musinsa.com/products/5316786?af_siteid=com.musinsa.store').goodsNo, '5316786'));
t('# 해시 포함', () => assert.strictEqual(extractGoodsNo('https://www.musinsa.com/products/5316786#review').goodsNo, '5316786'));
t('구 주소 store.musinsa.com/app/goods', () => assert.strictEqual(extractGoodsNo('https://store.musinsa.com/app/goods/5316786').goodsNo, '5316786'));
t('QR 재고조회 URL 재입력', () => assert.strictEqual(extractGoodsNo('https://pdp-web.musinsa.com/pdp/goods?barcode=4069988449597&optionCode=29893764&styleNo=KH7889&goodsNo=5727266&shopNo=82').goodsNo, '5727266'));
t('URL 내 다른 숫자(uid)에 속지 않음', () => assert.notStrictEqual(extractGoodsNo('https://www.musinsa.com/products/5316786?af_referrer_uid=1726842541865').goodsNo, '1726842541865'));

console.log('[2] 상품번호 숫자 직접 입력');
t('5316786', () => assert.deepStrictEqual(extractGoodsNo('5316786'), { ok: true, goodsNo: '5316786', source: 'number' }));
t('앞뒤 공백', () => assert.strictEqual(extractGoodsNo(' 5727266 ').goodsNo, '5727266'));

console.log('[오류 처리]');
for (const bad of ['', '   ', 'abc', '12', '12345678901', '0123456', '53167 86', 'https://www.google.com/search?q=5316786', 'https://www.musinsa.com/brand/nike', 'https://musinsa.page.link/abcd']) {
  t(`거부: ${JSON.stringify(bad)}`, () => { const r = extractGoodsNo(bad); assert.strictEqual(r.ok, false); assert.ok(r.error.length > 5); });
}

console.log('[공유 단축 링크]');
t('onelink 감지 → shortLink 반환', () => { const r = extractGoodsNo('https://musinsa.onelink.me/PvkC/a4yrcu1p'); assert.strictEqual(r.ok, false); assert.strictEqual(r.shortLink, 'https://musinsa.onelink.me/PvkC/a4yrcu1p'); });
t('공유 문구 속 onelink', () => assert.strictEqual(extractGoodsNo('[무신사] 자켓\nhttps://musinsa.onelink.me/PvkC/a4yrcu1p').shortLink, 'https://musinsa.onelink.me/PvkC/a4yrcu1p'));

console.log('[3] 매장별 URL 생성');
const expect = { '강남': 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=55', '잠실': 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=82', '성수': 'https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=25' };
for (const s of DEFAULT_STORES) t(`${s.name}(${s.shopNo})`, () => assert.strictEqual(buildStockUrl('5316786', s.shopNo), expect[s.name]));
t('barcode/optionCode/styleNo 미포함', () => { const u = new URL(buildStockUrl('5316786', '82')); assert.deepStrictEqual([...u.searchParams.keys()], ['goodsNo', 'shopNo']); });
t('잘못된 값은 예외', () => { assert.throws(() => buildStockUrl('abc', '82')); assert.throws(() => buildStockUrl('5316786', 'x')); });
console.log(`\n${pass} passed`);
