// 무신사 공유 단축 링크(musinsa.onelink.me/...)를 풀어서 상품번호를 돌려주는 함수.
// Vercel 서버리스 함수(/api/resolve?url=...) 겸 로컬 테스트 서버에서 공용으로 사용.
// 보안: 허용된 단축 링크 호스트만 조회합니다 (임의 주소 프록시 불가).
const ALLOWED_HOSTS = ['musinsa.onelink.me'];
const PRODUCT_RE = /musinsa\.com\/(?:products|app\/goods|goods)\/(\d+)/i;

function send(res, status, body) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Cache-Control', status === 200 ? 'public, max-age=86400' : 'no-store');
  res.end(JSON.stringify(body));
}

async function resolve(shortUrl) {
  let u;
  try { u = new URL(shortUrl); } catch (e) { return { status: 400, body: { ok: false, error: '잘못된 URL' } }; }
  if (u.protocol !== 'https:' || !ALLOWED_HOSTS.includes(u.hostname)) {
    return { status: 400, body: { ok: false, error: '허용되지 않은 링크입니다' } };
  }
  // 데스크톱 UA로 요청하면 301 Location 에 원래 상품 URL 이 들어 있음
  const r = await fetch(u.href, {
    redirect: 'manual',
    headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36' },
  });
  let url = r.headers.get('location') || '';
  if (!PRODUCT_RE.test(url) && r.status === 200) {
    const body = (await r.text()).replace(/\\u003D/gi, '=').replace(/\\u0026/gi, '&').replace(/\\\//g, '/');
    const m = body.match(/https:\/\/(?:www\.)?musinsa\.com\/(?:products|app\/goods|goods)\/\d+[^"'\s<>]*/i);
    url = m ? m[0] : '';
  }
  const m = url.match(PRODUCT_RE);
  if (!m) return { status: 404, body: { ok: false, error: '링크에서 상품번호를 찾지 못했습니다', upstreamStatus: r.status } };
  // url: Chrome 에서 단축 링크를 열었을 때 이동하는 실제 상품 주소
  return { status: 200, body: { ok: true, goodsNo: m[1], url } };
}

module.exports = async function handler(req, res) {
  try {
    const url = new URL(req.url, 'http://localhost').searchParams.get('url') || '';
    const out = await resolve(url);
    send(res, out.status, out.body);
  } catch (e) {
    send(res, 502, { ok: false, error: '단축 링크 조회 실패' });
  }
};
module.exports.resolve = resolve;
