package com.anduv.yasamrehberi;

import android.location.Address;
import android.location.Geocoder;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import android.content.Context;
import android.os.Environment;
import com.anduv.yasamrehberi.widget.VakitWidget;
import java.io.File;
import java.util.List;
import java.util.Locale;

/** Otomatik konum: koordinattan ilçe ve il adı, telefonun kendi Geocoder'ıyla. JS: kible.js yerAdi() */
@CapacitorPlugin(name = "YerAdi")
public class YerAdiPlugin extends Plugin {
    @PluginMethod
    public void bul(final PluginCall call) {
        final Double lat = call.getDouble("lat"), lon = call.getDouble("lon");
        if (lat == null || lon == null) { call.reject("koordinat yok"); return; }
        final Locale dil = "en".equals(call.getString("dil")) ? Locale.ENGLISH : new Locale("tr", "TR");
        new Thread(() -> {
            try {
                if (!Geocoder.isPresent()) { call.reject("geocoder yok"); return; }
                @SuppressWarnings("deprecation")
                List<Address> l = new Geocoder(getContext(), dil).getFromLocation(lat, lon, 1);
                if (l == null || l.isEmpty()) { call.reject("bulunamadı"); return; }
                Address a = l.get(0);
                String ilce = a.getSubAdminArea() != null ? a.getSubAdminArea() : (a.getLocality() != null ? a.getLocality() : "");
                JSObject r = new JSObject();
                r.put("ilce", ilce);
                r.put("il", a.getAdminArea() != null ? a.getAdminArea() : "");
                r.put("ulke", a.getCountryCode() != null ? a.getCountryCode() : "");
                call.resolve(r);
            } catch (Exception e) { call.reject(String.valueOf(e.getMessage())); }
        }).start();
    }

    /**
     * "Verilerimi sil": Capacitor, kamerayla çekilen öğün fotoğrafının tam boyunu uygulamanın Pictures klasöründe bırakır
     * (BridgeWebChromeClient.createImageFile). Onlar, widget'ın yer adı önbelleği ve sayfanın ağ önbelleği silinir; galeriye dokunulmaz.
     */
    @PluginMethod
    public void veriSil(final PluginCall call) {
        final Context c = getContext();
        int kalan = 0;
        File[] dosyalar = c.getExternalFilesDir(Environment.DIRECTORY_PICTURES) == null ? null : c.getExternalFilesDir(Environment.DIRECTORY_PICTURES).listFiles();
        if (dosyalar != null) for (File f : dosyalar) if (f.isFile() && !f.delete()) kalan++;
        c.getSharedPreferences("YasamRehberiWidget", Context.MODE_PRIVATE).edit().clear().commit();
        final int n = kalan;
        getActivity().runOnUiThread(() -> {
            getBridge().getWebView().clearCache(true);
            try { VakitWidget.hepsiniGuncelle(c); } catch (Exception ignored) { }
            if (n > 0) call.reject("Silinemeyen fotoğraf dosyası: " + n); else call.resolve();
        });
    }
}
