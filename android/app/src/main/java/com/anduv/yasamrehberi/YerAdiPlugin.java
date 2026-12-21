package com.anduv.yasamrehberi;

import android.location.Address;
import android.location.Geocoder;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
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
}
