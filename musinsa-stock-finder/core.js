/*
 * Musinsa Stock Finder – 핵심 로직 (브라우저 + Node 테스트 공용)
 *
 * ▼ 매장 추가/수정은 여기 DEFAULT_STORES 만 고치면 됩니다.
 *   (앱 화면의 "매장 추가"로 폰에만 저장되는 매장도 추가할 수 있습니다.)
 */
(function (root) {
  'use strict';

  var DEFAULT_STORES = [
    { name: '강남', shopNo: '55' },
    { name: '잠실', shopNo: '82' },
    { name: '성수', shopNo: '25' },
  ];

  var STOCK_BASE = 'https://pdp-web.musinsa.com/pdp/goods';

  // 무신사 상품 URL 패턴
  //  - https://www.musinsa.com/products/5316786?...
  //  - https://musinsa.com/products/5316786
  //  - https://store.musinsa.com/app/goods/5316786 (구 주소)
  //  - https://www.musinsa.com/app/goods/5316786   (구 주소)
  //  - https://pdp-web.musinsa.com/pdp/goods?goodsNo=5316786&shopNo=82 (QR 재고조회 주소)
  var PATTERNS = [
    /musinsa\.com\/products\/(\d+)/i,
    /musinsa\.com\/app\/goods\/(\d+)/i,
    /musinsa\.com\/goods\/(\d+)/i,
    /musinsa\.com\/[^\s]*[?&]goodsNo=(\d+)/i,
  ];

  /**
   * 입력값(URL 전체, 공유 문구, 숫자)에서 goodsNo 추출
   * @returns {{ok:true, goodsNo:string, source:string} | {ok:false, error:string}}
   */
  function extractGoodsNo(input) {
    var raw = String(input == null ? '' : input).trim();
    if (!raw) return { ok: false, error: '상품 URL 또는 상품번호를 입력해 주세요.' };

    // 1) 숫자만 입력 (공백/하이픈 허용 안 함)
    if (/^\d+$/.test(raw)) {
      if (raw.length < 4 || raw.length > 10) {
        return { ok: false, error: '상품번호는 4~10자리 숫자여야 합니다. (입력: ' + raw.length + '자리)' };
      }
      if (/^0/.test(raw)) return { ok: false, error: '상품번호는 0으로 시작할 수 없습니다.' };
      return { ok: true, goodsNo: raw, source: 'number' };
    }

    // 2) URL / 공유 문구 안의 무신사 상품 주소
    for (var i = 0; i < PATTERNS.length; i++) {
      var m = raw.match(PATTERNS[i]);
      if (m) return { ok: true, goodsNo: m[1], source: 'url' };
    }

    // 3) 무신사 앱 공유 단축 링크 (musinsa.onelink.me/…) → 서버 함수로 풀어야 함
    var short = findShortLink(raw);
    if (short) {
      return { ok: false, shortLink: short, error: '공유 링크에서 상품번호를 확인하는 중…' };
    }
    // 4) 그 밖에 상품번호가 없는 무신사 링크
    if (/musinsa|mss\.kr|onelink\.me|app\.link/i.test(raw)) {
      return {
        ok: false,
        error: '이 링크에는 상품번호가 들어 있지 않습니다(단축 링크일 수 있음). 링크를 브라우저에서 연 뒤 주소창의 전체 URL(…/products/숫자)을 복사해 주세요.',
      };
    }
    if (/https?:\/\//i.test(raw)) {
      return { ok: false, error: '무신사 상품 URL이 아닙니다. musinsa.com/products/숫자 형식의 주소를 넣어 주세요.' };
    }
    return { ok: false, error: '상품번호를 찾을 수 없습니다. 숫자만 입력하거나 무신사 상품 URL을 붙여넣어 주세요.' };
  }

  /** 텍스트 속 무신사 공유 단축 링크 찾기 */
  function findShortLink(text) {
    var m = String(text || '').match(/https:\/\/musinsa\.onelink\.me\/[A-Za-z0-9_\-\/]+/);
    return m ? m[0] : null;
  }

  function isValidShopNo(shopNo) {
    return /^\d{1,6}$/.test(String(shopNo || '').trim());
  }

  /** 재고조회 URL 생성 (goodsNo + shopNo 만 사용) */
  function buildStockUrl(goodsNo, shopNo) {
    if (!/^\d+$/.test(String(goodsNo))) throw new Error('invalid goodsNo: ' + goodsNo);
    if (!isValidShopNo(shopNo)) throw new Error('invalid shopNo: ' + shopNo);
    return STOCK_BASE + '?goodsNo=' + encodeURIComponent(goodsNo) + '&shopNo=' + encodeURIComponent(String(shopNo).trim());
  }

  var api = {
    DEFAULT_STORES: DEFAULT_STORES,
    STOCK_BASE: STOCK_BASE,
    extractGoodsNo: extractGoodsNo,
    findShortLink: findShortLink,
    buildStockUrl: buildStockUrl,
    isValidShopNo: isValidShopNo,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.MSF = api;
})(typeof self !== 'undefined' ? self : this);
