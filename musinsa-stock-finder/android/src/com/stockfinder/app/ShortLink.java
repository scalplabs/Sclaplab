package com.stockfinder.app;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** 무신사 공유 단축 링크(https://musinsa.onelink.me/...) → 상품번호 */
public final class ShortLink {
    private static final Pattern PRODUCT = Pattern.compile("musinsa\\.com/(?:products|app/goods|goods)/(\\d+)", Pattern.CASE_INSENSITIVE);

    public static String resolve(String shortUrl) {
        HttpURLConnection c = null;
        try {
            URL u = new URL(shortUrl);
            if (!"https".equals(u.getProtocol()) || !"musinsa.onelink.me".equals(u.getHost())) return null;
            c = (HttpURLConnection) u.openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            // 데스크톱 브라우저로 요청하면 301 Location 에 원래 상품 주소가 담겨 옴
            c.setRequestProperty("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36");
            int code = c.getResponseCode();
            String loc = c.getHeaderField("Location");
            if (loc != null) {
                Matcher m = PRODUCT.matcher(loc);
                if (m.find()) return m.group(1);
            }
            if (code == 200) {
                StringBuilder sb = new StringBuilder();
                BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
                String line;
                while ((line = r.readLine()) != null && sb.length() < 200000) sb.append(line);
                r.close();
                Matcher m = PRODUCT.matcher(sb.toString().replace("\\u003D", "="));
                if (m.find()) return m.group(1);
            }
            return null;
        } catch (Exception e) {
            return null;
        } finally {
            if (c != null) c.disconnect();
        }
    }

    // 개발용: java ShortLink https://musinsa.onelink.me/...
    public static void main(String[] a) { System.out.println(resolve(a[0])); }
}
