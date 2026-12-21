package com.anduv.yasamrehberi.widget;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.location.Address;
import android.location.Geocoder;
import android.os.Build;
import android.os.SystemClock;
import android.widget.RemoteViews;

import com.anduv.yasamrehberi.MainActivity;
import com.anduv.yasamrehberi.R;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.List;
import java.util.Locale;

/**
 * Ana ekran widget'ı: sıradaki vakit, geri sayım ve günün vakitleri.
 *
 * Tam tarama (21 Aralık 2026):
 * - Vakitler uygulamanın kendi hesabından gelir: uygulama "widget" anahtarına (Capacitor Preferences) önümüzdeki 400 günün
 *   tablosunu yazar (www/js/widget-veri.js). Böylece widget ile uygulama aynı dakikayı gösterir. Tablo yoksa ya da konum
 *   değiştiyse eski astronomik hesap yedektir (Vakit.java).
 * - Vakit girince yenileme: tam zamanlı alarm izni varsa tam vaktinde, yoksa uykuda da çalışan alarm; yeniden başlatma,
 *   uygulama güncellemesi, saat ve saat dilimi değişince de yeniden kurulur. Eskiden alarm gecikince sayaç eksiye düşüyordu.
 * - Yatsıdan sonra liste yarının vakitlerini gösterir; Türkçe saat eki (12:53'te, 17:46'da) doğru; İngilizce arayüzde İngilizce.
 * - Konumun il/ilçe adı (telefonun kendi adres çözücüsüyle, bir kez, önbellekli).
 */
public class VakitWidget extends AppWidgetProvider {
    static final String GUNCELLE = "com.anduv.yasamrehberi.widget.GUNCELLE";
    private static final int[] SATIR = {R.id.w_s0, R.id.w_s1, R.id.w_s2, R.id.w_s3, R.id.w_s4, R.id.w_s5};
    private static final int[] SAAT = {R.id.w_t0, R.id.w_t1, R.id.w_t2, R.id.w_t3, R.id.w_t4, R.id.w_t5};
    private static final int[] AD = {R.id.w_a0, R.id.w_a1, R.id.w_a2, R.id.w_a3, R.id.w_a4, R.id.w_a5};
    static final String[] AD_EN = {"Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"};

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) { for (int id : ids) ciz(c, m, id); }

    @Override
    public void onReceive(Context c, Intent i) {
        super.onReceive(c, i);
        String a = i.getAction();
        if (GUNCELLE.equals(a) || Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_DATE_CHANGED.equals(a)
                || Intent.ACTION_TIMEZONE_CHANGED.equals(a) || Intent.ACTION_BOOT_COMPLETED.equals(a)
                || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a) || "android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED".equals(a))
            hepsiniGuncelle(c);
    }

    public static void hepsiniGuncelle(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new ComponentName(c, VakitWidget.class))) ciz(c, m, id);
    }

    /** Uygulamanın kaydettikleri: konum (settings.konum), dil ve vakit tablosu (widget). */
    static final class Veri { double lat, lon; boolean konumVar, en; String ad; JSONObject tablo; }

    static Veri veri(Context c) {
        Veri v = new Veri();
        v.lat = Vakit.KOORD[33][0]; v.lon = Vakit.KOORD[33][1];   // İstanbul
        SharedPreferences sp = c.getSharedPreferences("CapacitorStorage", Context.MODE_PRIVATE);
        try {
            String s = sp.getString("settings", null);
            if (s != null) {
                JSONObject k = new JSONObject(s).optJSONObject("konum");
                if (k != null && k.has("lat")) { v.lat = k.getDouble("lat"); v.lon = k.getDouble("lon"); v.konumVar = true; }
            }
        } catch (Exception ignored) { }
        try {
            String w = sp.getString("widget", null);
            if (w != null) {
                JSONObject j = new JSONObject(w);
                v.en = "en".equals(j.optString("dil"));

                // tablo yalnız aynı konum için geçerli (konum değişip tablo yazılmadan önce yanlış vakit göstermesin)
                if (v.konumVar && j.has("v") && Math.abs(j.optDouble("lat", 999) - v.lat) < 0.001 && Math.abs(j.optDouble("lon", 999) - v.lon) < 0.001) {
                    v.tablo = j;
                    if (!j.isNull("ad") && !j.optString("ad").isEmpty()) v.ad = j.optString("ad");
                }
            }
        } catch (Exception ignored) { }
        return v;
    }

    /** Bir Türkiye günü için altı vakit: önce uygulamanın tablosu, yoksa yedek hesap. */
    static int[] gun(Veri v, int[] g) {
        if (v.tablo != null) {
            try {
                String[] p = v.tablo.getString("gun0").split("-");
                long fark = Math.round((Vakit.gunBasi(g) - Vakit.gunBasi(new int[]{Integer.parseInt(p[0]), Integer.parseInt(p[1]), Integer.parseInt(p[2])})) / 86_400_000.0);
                JSONArray a = v.tablo.getJSONArray("v");
                if (fark >= 0 && (fark + 1) * 6 <= a.length()) {
                    int[] r = new int[6];
                    for (int i = 0; i < 6; i++) r[i] = a.getInt((int) fark * 6 + i);
                    return r;
                }
            } catch (Exception ignored) { }
        }
        return Vakit.hesapla(g[0], g[1], g[2], v.lat, v.lon);
    }

    /** Sıradaki vakit (gerekirse yarının imsakı) ve listede gösterilecek gün */
    static final class Durum { int[] liste; int siradaki; long ms; boolean yarin; }

    static Durum durum(Veri v, long now) {
        Durum r = new Durum();
        int[] g = Vakit.trGun(now);
        int[] bugun = gun(v, g);
        long base = Vakit.gunBasi(g);
        for (int k = 0; k < 6; k++) {
            long t = base + bugun[k] * 60_000L;
            if (t > now) { r.siradaki = k; r.ms = t; r.liste = bugun; return r; }
        }
        int[] y = Vakit.trGun(base + 36 * 3_600_000L);
        int[] yarin = gun(v, y);
        r.siradaki = 0; r.yarin = true; r.liste = yarin;
        r.ms = Vakit.gunBasi(y) + yarin[0] * 60_000L;
        return r;
    }

    /** Türkçe saat eki: 12:53'te, 17:46'da, 13:00'te (son okunan sayıya göre ünlü ve ünsüz uyumu) */
    static String ek(int dk) {
        int s = (dk / 60) % 24, d = dk % 60;
        int n = d != 0 ? d : s;
        if (n == 0) return "'da";
        int b = n % 10;
        if (b != 0) return new String[]{"", "'de", "'de", "'te", "'te", "'te", "'da", "'de", "'de", "'da"}[b];
        return new String[]{"", "'da", "'de", "'da", "'ta", "'de"}[n / 10];
    }

    static void ciz(Context c, AppWidgetManager m, int id) {
        long now = System.currentTimeMillis();
        Veri v = veri(c);
        Durum d = durum(v, now);
        RemoteViews r = new RemoteViews(c.getPackageName(), R.layout.widget_vakit);
        r.setTextViewText(R.id.w_baslik, v.en ? (d.yarin ? "NEXT · TOMORROW" : "NEXT PRAYER") : (d.yarin ? "SIRADAKİ · YARIN" : "SIRADAKİ VAKİT"));
        r.setTextViewText(R.id.w_ad, v.en ? AD_EN[d.siradaki] : Vakit.AD[d.siradaki]);
        int dk = d.liste[d.siradaki];
        r.setTextViewText(R.id.w_saat, v.en ? "at " + Vakit.hhmm(dk) : Vakit.hhmm(dk) + ek(dk));
        String yer = v.konumVar ? (v.ad != null ? v.ad : yerAdi(c, v)) : null;
        r.setTextViewText(R.id.w_yer, v.konumVar
                ? (yer != null ? yer : (v.en ? "Your location" : "Konumuna göre"))
                : (v.en ? "Istanbul · set your location in the app" : "İstanbul · uygulamada konumunu seç"));
        // Geri sayım: kronometre kendisi akar; vakit girince alarm yeniden çizer
        r.setChronometer(R.id.w_sayac, SystemClock.elapsedRealtime() + (d.ms - now), null, true);
        r.setChronometerCountDown(R.id.w_sayac, true);
        long gunBasi = Vakit.gunBasi(Vakit.trGun(now));
        for (int i = 0; i < 6; i++) {
            boolean on = i == d.siradaki;
            r.setTextViewText(SAAT[i], Vakit.hhmm(d.liste[i]));
            r.setTextViewText(AD[i], v.en ? AD_EN[i] : Vakit.AD[i]);
            r.setInt(SATIR[i], "setBackgroundColor", on ? Color.parseColor("#E9C766") : (i % 2 == 1 ? Color.parseColor("#E7DFC8") : Color.parseColor("#EFE8D4")));
            boolean gecti = !d.yarin && !on && gunBasi + d.liste[i] * 60_000L < now;
            int renk = Color.parseColor(gecti ? "#7D7461" : "#1F2328");
            r.setTextColor(SAAT[i], renk); r.setTextColor(AD[i], renk);
        }
        Intent ac = new Intent(c, MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        r.setOnClickPendingIntent(R.id.w_kok, PendingIntent.getActivity(c, 0, ac, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        m.updateAppWidget(id, r);
        alarmKur(c, d.ms + 1000);
    }

    /** Vakit girince yeniden çiz. Tam zamanlı alarm izni varsa tam vaktinde; yoksa uykuda da çalışan (birkaç dakika gecikebilen) alarm. */
    static void alarmKur(Context c, long zaman) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        PendingIntent pi = PendingIntent.getBroadcast(c, 1, new Intent(c, VakitWidget.class).setAction(GUNCELLE),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        try {
            if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms()) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, zaman, pi);
            else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, zaman, pi);
        } catch (SecurityException e) {
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, zaman, pi);
        }
    }

    /** İl/ilçe adı: önbellekte varsa hemen; yoksa arka planda bir kez çözülür, sonra widget yeniden çizilir. */
    static String yerAdi(Context c, Veri v) {
        SharedPreferences sp = c.getSharedPreferences("YasamRehberiWidget", Context.MODE_PRIVATE);
        String anahtar = String.format(Locale.US, "%.2f,%.2f,%s", v.lat, v.lon, v.en ? "en" : "tr");
        String ad = sp.getString("ad:" + anahtar, null);
        if (ad != null) return ad.isEmpty() ? null : ad;
        if (!Geocoder.isPresent() || System.currentTimeMillis() - sp.getLong("bekliyor:" + anahtar, 0) < 10 * 60_000L) return null;
        sp.edit().putLong("bekliyor:" + anahtar, System.currentTimeMillis()).apply();
        final Context app = c.getApplicationContext();
        final double lat = v.lat, lon = v.lon;
        final Locale dil = v.en ? Locale.ENGLISH : new Locale("tr", "TR");
        new Thread(() -> {
            String bulunan = "";
            try {
                @SuppressWarnings("deprecation")
                List<Address> l = new Geocoder(app, dil).getFromLocation(lat, lon, 1);
                if (l != null && !l.isEmpty()) {
                    Address a = l.get(0);
                    String il = a.getAdminArea(), ilce = a.getSubAdminArea();
                    if (ilce != null) bulunan = ilce;            // ilçe (ör. Bahçelievler), widget'a sığar
                    else if (a.getLocality() != null) bulunan = a.getLocality();
                    else if (il != null) bulunan = il;
                }
            } catch (Exception ignored) { }
            SharedPreferences.Editor e = app.getSharedPreferences("YasamRehberiWidget", Context.MODE_PRIVATE).edit();
            e.remove("bekliyor:" + anahtar);
            if (!bulunan.isEmpty()) e.putString("ad:" + anahtar, bulunan);   // bulunamadıysa (ağ yok) sonra yeniden denenir
            e.apply();
            if (!bulunan.isEmpty()) hepsiniGuncelle(app);
        }).start();
        return null;
    }
}
