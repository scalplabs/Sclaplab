package com.stockfinder.app;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private WebView web;
    private boolean pageReady = false;
    private String pendingShare = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.parseColor("#f4f4f5"));
        getWindow().getDecorView().setSystemUiVisibility(android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);

        web = new WebView(this);
        setContentView(web);
        WebSettings ws = web.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);           // 마지막 매장 / 추가 매장 기억
        ws.setAllowFileAccess(true);
        web.addJavascriptInterface(new Bridge(), "Android");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                if (url.startsWith("file:")) return false;
                openExternal(url);               // 재고조회 페이지는 외부 브라우저/무신사 앱으로
                return true;
            }
            @Override
            public void onPageFinished(WebView view, String url) {
                pageReady = true;
                flushShare();
            }
        });

        handleIntent(getIntent());
        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onNewIntent(Intent intent) {   // 앱이 열려 있을 때 다시 공유한 경우
        super.onNewIntent(intent);
        setIntent(intent);
        handleIntent(intent);
        flushShare();
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }

    private void handleIntent(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) return;
        String text = intent.getStringExtra(Intent.EXTRA_TEXT);
        String subject = intent.getStringExtra(Intent.EXTRA_SUBJECT);
        String all = ((subject == null ? "" : subject) + " " + (text == null ? "" : text)).trim();
        if (!all.isEmpty()) pendingShare = all;
        intent.setAction(Intent.ACTION_MAIN);      // 화면 회전 등으로 다시 처리되지 않게
    }

    private void flushShare() {
        if (!pageReady || pendingShare == null) return;
        String js = "window.__receiveShare && window.__receiveShare(" + JSONObject.quote(pendingShare) + ")";
        pendingShare = null;
        web.evaluateJavascript(js, null);
    }

    private void openExternal(String url) {
        try {
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            i.addCategory(Intent.CATEGORY_BROWSABLE);
            startActivity(i);
        } catch (Exception e) {
            android.widget.Toast.makeText(this, "링크를 열 앱이 없습니다", android.widget.Toast.LENGTH_SHORT).show();
        }
    }

    /**
     * 재고조회 페이지 열기.
     * preferApp=true: 무신사 앱 딥링크(musinsaad://web?link=...)로 무신사 앱 안에서 열기.
     *   이 형식은 무신사 공유 단축 링크가 앱을 열 때 쓰는 것과 같은 형식입니다.
     *   무신사 앱이 없거나 열 수 없으면 웹 브라우저로 엽니다.
     */
    private void openStock(String url, boolean preferApp) {
        if (preferApp) {
            try {
                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("musinsaad://web?link=" + Uri.encode(url)));
                i.addCategory(Intent.CATEGORY_BROWSABLE);
                startActivity(i);
                return;
            } catch (Exception e) {
                // 무신사 앱 없음 → 웹으로
            }
        }
        openExternal(url);
    }

    /** 웹 화면(index.html)에서 window.Android 로 호출하는 기능 */
    class Bridge {
        @JavascriptInterface
        public void openStock(final String url, final boolean preferApp) {
            if (url == null || !url.startsWith("https://pdp-web.musinsa.com/")) return;
            runOnUiThread(new Runnable() { public void run() { MainActivity.this.openStock(url, preferApp); } });
        }

        @JavascriptInterface
        public void copy(String text) {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("Stock Finder URL", text));
        }

        @JavascriptInterface
        public String paste() {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            ClipData c = cm.getPrimaryClip();
            if (c == null || c.getItemCount() == 0) return "";
            CharSequence t = c.getItemAt(0).coerceToText(MainActivity.this);
            return t == null ? "" : t.toString();
        }

        @JavascriptInterface
        public void resolve(final String shortUrl, final int seq) {
            new Thread(new Runnable() {
                public void run() {
                    final String goodsNo = ShortLink.resolve(shortUrl);
                    web.post(new Runnable() {
                        public void run() {
                            web.evaluateJavascript("window.__resolved(" + seq + "," + JSONObject.quote(goodsNo == null ? "" : goodsNo) + ")", null);
                        }
                    });
                }
            }).start();
        }
    }
}
