// Yaşam Rehberi — saat kadranı parçası (watchOS) ve telefon ana ekran / kilit ekranı widget'ı (iOS): sıradaki vakit ve kalan süre.
// Aynı dosya iki hedefte derlenir: YasamRehberiKomplikasyon (watchOS) ve YasamRehberiWidget (iOS).
// Varsayılan: saatin konumu (otomatik). İstenirse kadrana eklerken bir il seçilir. Vakit hesabı uygulamayla aynı (Vakit.swift).
import WidgetKit
import SwiftUI
import AppIntents
import CoreLocation

// MARK: - İl seçimi (kadran ayarı)

struct IlSecenek: AppEntity {
    let id: Int
    static var typeDisplayRepresentation: TypeDisplayRepresentation = "İl"
    static var defaultQuery = IlSorgu()
    var displayRepresentation: DisplayRepresentation { DisplayRepresentation(title: "\(Vakit.il[id - 1])") }
}

struct IlSorgu: EntityQuery {
    func entities(for identifiers: [Int]) async throws -> [IlSecenek] {
        identifiers.filter { (1...81).contains($0) }.map { IlSecenek(id: $0) }
    }
    func suggestedEntities() async throws -> [IlSecenek] {
        (1...81).sorted { Vakit.il[$0 - 1].compare(Vakit.il[$1 - 1], locale: Locale(identifier: "tr_TR")) == .orderedAscending }
            .map { IlSecenek(id: $0) }
    }
    func defaultResult() async -> IlSecenek? { nil }   // boş = konumum (otomatik)
}

struct VakitAyari: WidgetConfigurationIntent {
    static var title: LocalizedStringResource = "Vakit"
    static var description = IntentDescription("Sıradaki namaz vakti ve kalan süre")
    @Parameter(title: "İl (boş: konumum)") var il: IlSecenek?
    init() {}
}

// MARK: - Zaman çizelgesi

struct VakitKaydi: TimelineEntry {
    let date: Date
    let ad: String       // sıradaki vaktin adı
    let saat: String     // HH:MM
    let zaman: Date      // sıradaki vaktin anı (geri sayım için)
    let ilAdi: String
    var bugun: [Int] = []    // günün altı vakti (dakika)
    var siradaki: Int = 2
    var yarin: Bool = false
    var kalanMod: Bool = false   // "Kalan süre" komplikasyonu: AKŞ 00:41
}

struct VakitSaglayici: AppIntentTimelineProvider {
    var kalanMod = false
    func placeholder(in context: Context) -> VakitKaydi {
        VakitKaydi(date: .now, ad: "Öğle", saat: "12:53", zaman: .now.addingTimeInterval(2460), ilAdi: "İstanbul", bugun: [370, 457, 773, 932, 1078, 1160], siradaki: 2, kalanMod: kalanMod)
    }
    #if os(watchOS)
    // watchOS'ta kadran ayarı öneri listesinden seçilir: her il bir seçenek (alfabetik)
    func recommendations() -> [AppIntentRecommendation<VakitAyari>] {
        [AppIntentRecommendation(intent: VakitAyari(), description: "Konumum (otomatik)")] +
        (1...81).sorted { Vakit.il[$0 - 1].compare(Vakit.il[$1 - 1], locale: Locale(identifier: "tr_TR")) == .orderedAscending }
            .map { no in
                var ayar = VakitAyari()
                ayar.il = IlSecenek(id: no)
                return AppIntentRecommendation(intent: ayar, description: Vakit.il[no - 1])
            }
    }
    #endif
    func snapshot(for configuration: VakitAyari, in context: Context) async -> VakitKaydi {
        kayit(yer: await yer(configuration), an: .now)
    }

    /// Seçili il varsa o; yoksa cihazın şu anki konumu (widget kendisi bir kez ister, şehir adıyla);
    /// alınamazsa son bilinen konum; o da yoksa İstanbul.
    /// (Kullanıcı görüşü, 11 Aralık 2026: "kilit ekranında hep İstanbul görünüyor" — eskiden yalnız önbellekteki
    /// konuma bakılıyordu, widget sürecinde o hep boş geliyordu.)
    private func yer(_ c: VakitAyari) async -> (lat: Double, lon: Double, ad: String) {
        if let il = c.il?.id {
            let (lat, lon) = Vakit.koord[il - 1]
            return (lat, lon, Vakit.il[il - 1])
        }
        let d = UserDefaults.standard
        if let l = await TekKonum().al() {
            let lat = l.coordinate.latitude, lon = l.coordinate.longitude
            var ad = d.string(forKey: "wSonAd") ?? "Konumum"
            let eskiLat = d.object(forKey: "wSonLat") as? Double, eskiLon = d.object(forKey: "wSonLon") as? Double
            let uzak = eskiLat == nil || abs((eskiLat ?? 0) - lat) + abs((eskiLon ?? 0) - lon) > 0.05
            if uzak || d.string(forKey: "wSonAd") == nil { ad = await TekKonum.sehirAdi(l) ?? "Konumum" }
            d.set(lat, forKey: "wSonLat"); d.set(lon, forKey: "wSonLon"); d.set(ad, forKey: "wSonAd")
            return (lat, lon, ad)
        }
        if let lat = d.object(forKey: "wSonLat") as? Double, let lon = d.object(forKey: "wSonLon") as? Double {
            return (lat, lon, d.string(forKey: "wSonAd") ?? "Konumum")
        }
        let (lat, lon) = Vakit.koord[33]
        return (lat, lon, "İstanbul")
    }
    func timeline(for configuration: VakitAyari, in context: Context) async -> Timeline<VakitKaydi> {
        let y = await yer(configuration)
        var kayitlar: [VakitKaydi] = []
        var an = Date()
        if kalanMod {
            // Saniyesiz geri sayım: her dakika başında bir kayıt, önümüzdeki 2 saat (watchOS sınırları içinde)
            let dakikaBasi = Date(timeIntervalSince1970: (an.timeIntervalSince1970 / 60).rounded(.down) * 60)
            kayitlar.append(kayit(yer: y, an: an))
            for i in 1...120 { kayitlar.append(kayit(yer: y, an: dakikaBasi.addingTimeInterval(Double(i) * 60))) }
            return Timeline(entries: kayitlar, policy: .atEnd)
        }
        // Şimdiden başlayıp her vakit girişinde yeni kayıt: önümüzdeki ~24 saat
        for _ in 0..<7 {
            let k = kayit(yer: y, an: an)
            kayitlar.append(k)
            an = k.zaman.addingTimeInterval(1)
        }
        return Timeline(entries: kayitlar, policy: .after(an))
    }
    private func kayit(yer: (lat: Double, lon: Double, ad: String), an: Date) -> VakitKaydi {
        let d = Vakit.durum(lat: yer.lat, lon: yer.lon, an)
        let dk = Int((d.zaman.timeIntervalSince(Vakit.gunBasi(Vakit.trGun(d.zaman))) / 60).rounded())
        return VakitKaydi(date: an, ad: Vakit.ad[d.siradaki], saat: Vakit.hhmm(dk), zaman: d.zaman, ilAdi: yer.ad,
                          bugun: d.bugun, siradaki: d.siradaki, yarin: d.yarin, kalanMod: kalanMod)
    }
}

// MARK: - Görünüm

struct VakitGorunum: View {
    @Environment(\.widgetFamily) private var aile
    let k: VakitKaydi
    private var saatParca: (String, String) { let p = k.saat.split(separator: ":"); return p.count == 2 ? (String(p[0]), String(p[1])) : (k.saat, "") }
    private var kisaAd: String { k.ad.count > 6 ? String(k.ad.prefix(5)) : k.ad }

    /// Vakte kalan süre, saniyesiz: "00:41" (yukarı yuvarlanır; vakit girmeden 00:00 görünmez)
    private var kalan: String { let m = max(1, Int((k.zaman.timeIntervalSince(k.date) / 60).rounded(.up))); return String(format: "%02d:%02d", m / 60, m % 60) }
    private var ucHarf: String { String(k.ad.prefix(3)) }

    var body: some View {
        if k.kalanMod { kalanGorunum } else { saatGorunum }
    }

    // "Kalan süre" komplikasyonu (Oğuzhan'ın önerisi): AKŞ 00:41; yer varsa vakit saatiyle birlikte
    @ViewBuilder private var kalanGorunum: some View {
        switch aile {
        case .accessoryInline:
            ViewThatFits {
                Text("\(k.ad) \(k.saat) · \(kalan)")
                Text("\(ucHarf) \(k.saat) · \(kalan)")
                Text("\(k.ad) \(kalan)")
                Text("\(ucHarf) \(kalan)")
                Text(kalan)
            }
        case .accessoryCircular:
            VStack(spacing: -1) {
                Text(kisaAd).font(.system(size: 10, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.6)
                Text(kalan).font(.system(size: 16, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
                Text(k.saat).font(.system(size: 10, weight: .medium)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5).opacity(0.75)
            }
        #if os(watchOS)
        case .accessoryCorner:
            Text(kalan).font(.system(size: 14, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
                .widgetLabel { Text("\(k.ad) \(k.saat)") }
        #endif
        default: // accessoryRectangular
            VStack(alignment: .leading, spacing: 1) {
                Text("\(k.ad) · \(k.saat)").font(.system(size: 15, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6)
                Text("\(kalan) kaldı").font(.system(size: 20, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                Text(k.ilAdi).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    @ViewBuilder private var saatGorunum: some View {
        switch aile {
        case .accessoryInline:
            // Tek satırlık yer (Fotoğraflar/Portre kadranının alt yazısı) dar: "AKŞAM 17…" diye kesilmesin.
            // Sığana kadar kısalt: "Akşam 17:45" → "Akş 17:45" → "17:45"; saat her zaman tam görünür.
            ViewThatFits {
                Text("\(k.ad) \(k.saat)")
                Text("\(String(k.ad.prefix(3))) \(k.saat)")
                Text(k.saat)
            }
        case .accessoryCircular:
            // Dar halkada "12:…" diye kesilmesin: saat ve dakika alt alta, gerekirse küçülür
            VStack(spacing: -1) {
                Text(kisaAd).font(.system(size: 10, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.6)
                Text(saatParca.0).font(.system(size: 17, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
                Text(saatParca.1).font(.system(size: 13, weight: .semibold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
            }
        #if os(watchOS)
        case .accessoryCorner:
            // Köşe en dar yer: "12:47" sığmazsa küçülür, yine sığmazsa "12⁴⁷" biçimine geçer; asla "12:…" olmaz
            ViewThatFits {
                Text(k.saat).font(.system(size: 14, weight: .bold)).monospacedDigit().lineLimit(1)
                (Text(saatParca.0).font(.system(size: 15, weight: .bold)) + Text(saatParca.1).font(.system(size: 9, weight: .bold)).baselineOffset(5))
                    .monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
            }
            .widgetLabel { Text("\(k.ad) \(k.saat)") }
        #else
        case .systemSmall:
            KucukWidget(k: k)
        case .systemMedium:
            OrtaWidget(k: k)
        #endif
        default: // accessoryRectangular
            VStack(alignment: .leading, spacing: 1) {
                Text("\(k.ad) · \(k.saat)").font(.system(size: 15, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6)
                Text(k.zaman, style: .timer).font(.system(size: 20, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                Text(k.ilAdi).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

// MARK: - Telefon widget'ları (FM2010 çizgisi: koyu bar, yeşil bant, krem panel)

private enum Renk {
    static let bar = Color(red: 0.078, green: 0.090, blue: 0.102)
    static let bant = Color(red: 0.114, green: 0.302, blue: 0.212)
    static let panel = Color(red: 0.937, green: 0.910, blue: 0.831)
    static let altin = Color(red: 0.914, green: 0.780, blue: 0.400)
    static let murekkep = Color(red: 0.122, green: 0.137, blue: 0.157)
    static let soluk = Color(red: 0.490, green: 0.455, blue: 0.380)
}

struct ArkaPlan: View {
    @Environment(\.widgetFamily) private var aile
    var body: some View {
        switch aile {
        case .accessoryRectangular, .accessoryCircular, .accessoryInline: Color.clear
        #if os(watchOS)
        case .accessoryCorner: Color.clear
        #endif
        default: Renk.panel
        }
    }
}

#if os(iOS)
struct KucukWidget: View {
    let k: VakitKaydi
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(k.yarin ? "SIRADAKİ · YARIN" : "SIRADAKİ VAKİT").font(.system(size: 10, weight: .heavy)).kerning(1)
                .foregroundStyle(.white).padding(.horizontal, 6).padding(.vertical, 3).background(Renk.bant)
            Text(k.ad).font(.system(size: 28, weight: .bold)).foregroundStyle(Renk.murekkep).minimumScaleFactor(0.6).lineLimit(1)
            Text("\(k.saat)'de").font(.system(size: 13)).foregroundStyle(Renk.soluk)
            Spacer(minLength: 0)
            Text(k.zaman, style: .timer).font(.system(size: 24, weight: .bold)).monospacedDigit().foregroundStyle(Renk.murekkep)
            Text(k.ilAdi).font(.system(size: 10, weight: .semibold)).foregroundStyle(Renk.soluk).lineLimit(1)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
    }
}

struct OrtaWidget: View {
    let k: VakitKaydi
    var body: some View {
        HStack(spacing: 12) {
            KucukWidget(k: k)
            VStack(spacing: 0) {
                ForEach(0..<6, id: \.self) { i in
                    let on = !k.yarin && i == k.siradaki
                    HStack {
                        Text(Vakit.ad[i]).font(.system(size: 13, weight: on ? .bold : .regular))
                        Spacer()
                        Text(k.bugun.count == 6 ? Vakit.hhmm(k.bugun[i]) : "--:--").font(.system(size: 13, weight: .bold)).monospacedDigit().lineLimit(1).fixedSize()
                    }
                    .foregroundStyle(Renk.murekkep)
                    .padding(.horizontal, 8).frame(maxHeight: .infinity)
                    .background(on ? Renk.altin : (i % 2 == 1 ? Renk.panel.opacity(0.0) : Color.black.opacity(0.04)))
                }
            }
            .overlay(Rectangle().stroke(Color.black.opacity(0.15), lineWidth: 1))
        }
    }
}
#endif

@main
struct YasamRehberiKomplikasyonlar: WidgetBundle {
    var body: some Widget {
        YasamRehberiKomplikasyon()
        YasamRehberiKalanSure()
        YasamRehberiOruc()
    }
}

/// Kadranda "AKŞ 00:41": sıradaki vakte kalan süre, saniyesiz, dakikada bir güncellenir
struct YasamRehberiKalanSure: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind: "YasamRehberiKalan", intent: VakitAyari.self, provider: VakitSaglayici(kalanMod: true)) { k in
            VakitGorunum(k: k).containerBackground(for: .widget) { ArkaPlan() }
        }
        .configurationDisplayName("Vakte kalan süre")
        .description("Sıradaki vakte kalan süre, saniyesiz (ör. Akş 00:41)")
        #if os(watchOS)
        .supportedFamilies([.accessoryRectangular, .accessoryCircular, .accessoryCorner, .accessoryInline])
        #else
        .supportedFamilies([.accessoryRectangular, .accessoryCircular, .accessoryInline])
        #endif
    }
}

struct YasamRehberiKomplikasyon: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind: "YasamRehberiVakit", intent: VakitAyari.self, provider: VakitSaglayici()) { k in
            VakitGorunum(k: k).containerBackground(for: .widget) { ArkaPlan() }
        }
        .configurationDisplayName("Sıradaki vakit")
        .description("Sıradaki namaz vakti ve kalan süre")
        #if os(watchOS)
        .supportedFamilies([.accessoryRectangular, .accessoryCircular, .accessoryCorner, .accessoryInline])
        #else
        .supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular, .accessoryCircular, .accessoryInline])
        #endif
    }
}


// MARK: - İftar · Sahur (Ramazan'da geri sayım; Ramazan dışında Ramazan'a kalan gün)

struct OrucKaydi: TimelineEntry {
    let date: Date
    let oruc: Vakit.Oruc?
    let kalanGun: Int?
    let ilAdi: String
}

struct OrucSaglayici: TimelineProvider {
    func placeholder(in context: Context) -> OrucKaydi {
        OrucKaydi(date: .now, oruc: Vakit.Oruc(iftar: true, hedef: .now.addingTimeInterval(5400), gun: 12), kalanGun: 0, ilAdi: "İstanbul")
    }
    func getSnapshot(in context: Context, completion: @escaping (OrucKaydi) -> Void) {
        Task { @MainActor in completion(kayit(await yer(), .now)) }
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<OrucKaydi>) -> Void) {
        Task { @MainActor in
            let y = await yer()
            var kayitlar = [kayit(y, .now)]
            // Sahur → iftar → sahur geçişlerinde yeni kayıt; sayaç kendisi saniye saniye akar
            var an = Date()
            for _ in 0..<4 {
                guard let o = Vakit.oruc(lat: y.lat, lon: y.lon, an) else { break }
                an = o.hedef.addingTimeInterval(1)
                kayitlar.append(kayit(y, an))
            }
            let yarin = Vakit.gunBasi(Vakit.trGun(Date().addingTimeInterval(86400)))
            completion(Timeline(entries: kayitlar, policy: .after(min(yarin, kayitlar.last!.date.addingTimeInterval(60)))))
        }
    }
    private func kayit(_ y: (lat: Double, lon: Double, ad: String), _ an: Date) -> OrucKaydi {
        OrucKaydi(date: an, oruc: Vakit.oruc(lat: y.lat, lon: y.lon, an), kalanGun: Vakit.ramazanaKalan(an), ilAdi: y.ad)
    }
    /// Konum: tek seferlik, alınamazsa son bilinen, o da yoksa İstanbul (vakit widget'ıyla aynı sıra)
    @MainActor private func yer() async -> (lat: Double, lon: Double, ad: String) {
        let d = UserDefaults.standard
        if let l = await TekKonum().al() { return (l.coordinate.latitude, l.coordinate.longitude, d.string(forKey: "wSonAd") ?? "Konumum") }
        if let lat = d.object(forKey: "wSonLat") as? Double, let lon = d.object(forKey: "wSonLon") as? Double {
            return (lat, lon, d.string(forKey: "wSonAd") ?? "Konumum")
        }
        let (lat, lon) = Vakit.koord[33]
        return (lat, lon, "İstanbul")
    }
}

struct OrucGorunum: View {
    @Environment(\.widgetFamily) private var aile
    let k: OrucKaydi
    private var hedefSaat: String {
        guard let o = k.oruc else { return "" }
        return Vakit.hhmm(Int((o.hedef.timeIntervalSince(Vakit.gunBasi(Vakit.trGun(o.hedef))) / 60).rounded()))
    }
    var body: some View {
        if let o = k.oruc {
            let etiket = o.iftar ? "İftar" : "Sahur"
            switch aile {
            case .accessoryInline:
                ViewThatFits {
                    Text("\(etiket) \(hedefSaat) · ") + Text(o.hedef, style: .timer)
                    Text(o.hedef, style: .timer)
                }
            case .accessoryCircular:
                VStack(spacing: -1) {
                    Text(etiket).font(.system(size: 10, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.6)
                    Text(o.hedef, style: .timer).font(.system(size: 13, weight: .bold)).monospacedDigit()
                        .multilineTextAlignment(.center).lineLimit(1).minimumScaleFactor(0.5)
                    Text(hedefSaat).font(.system(size: 10, weight: .medium)).monospacedDigit().opacity(0.75)
                }
            #if os(watchOS)
            case .accessoryCorner:
                Text(o.hedef, style: .timer).font(.system(size: 13, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.5)
                    .widgetLabel { Text("\(etiket) \(hedefSaat)") }
            #endif
            default:
                VStack(alignment: .leading, spacing: 1) {
                    Text("\(o.iftar ? "İftara" : "Sahura") kalan · \(hedefSaat)").font(.system(size: 14, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6)
                    Text(o.hedef, style: .timer).font(.system(size: 22, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                    Text("Ramazan'ın \(o.gun). günü · \(k.ilAdi)").font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        } else {
            let metin = k.kalanGun.map { "Ramazan'a \($0) gün" } ?? "Ramazan"
            switch aile {
            case .accessoryInline: Text(metin)
            case .accessoryCircular:
                VStack(spacing: -1) {
                    Text("Ramazan").font(.system(size: 9, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.6)
                    Text(k.kalanGun.map(String.init) ?? "–").font(.system(size: 18, weight: .bold)).monospacedDigit()
                    Text("gün").font(.system(size: 9)).opacity(0.75)
                }
            #if os(watchOS)
            case .accessoryCorner:
                Text(k.kalanGun.map(String.init) ?? "–").font(.system(size: 14, weight: .bold)).monospacedDigit()
                    .widgetLabel { Text("Ramazan'a") }
            #endif
            default:
                VStack(alignment: .leading, spacing: 1) {
                    Text("İftar · Sahur").font(.system(size: 14, weight: .bold))
                    Text(metin).font(.system(size: 18, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                    Text("Ramazan'da geri sayım burada").font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

struct YasamRehberiOruc: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "YasamRehberiOruc", provider: OrucSaglayici()) { k in
            OrucGorunum(k: k).containerBackground(for: .widget) { ArkaPlan() }
        }
        .configurationDisplayName("İftar · Sahur")
        .description("Ramazan'da iftara ve sahura kalan süre")
        #if os(watchOS)
        .supportedFamilies([.accessoryRectangular, .accessoryCircular, .accessoryCorner, .accessoryInline])
        #else
        .supportedFamilies([.accessoryRectangular, .accessoryCircular, .accessoryInline])
        #endif
    }
}

/// Widget/komplikasyon sürecinde tek seferlik konum (il düzeyi yeter), 8 sn zaman aşımıyla
@MainActor
final class TekKonum: NSObject, CLLocationManagerDelegate {
    private var m: CLLocationManager?
    private var bekleyen: CheckedContinuation<CLLocation?, Never>?

    func al() async -> CLLocation? {
        let m = CLLocationManager()
        self.m = m
        switch m.authorizationStatus {
        case .denied, .restricted, .notDetermined: return m.location
        default: break
        }
        if let l = m.location, abs(l.timestamp.timeIntervalSinceNow) < 15 * 60 { return l }
        return await withCheckedContinuation { c in
            bekleyen = c
            m.delegate = self
            m.desiredAccuracy = kCLLocationAccuracyKilometer
            m.requestLocation()
            DispatchQueue.main.asyncAfter(deadline: .now() + 8) { [weak self] in self?.bitir(m.location) }
        }
    }
    nonisolated func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        let l = locations.last
        Task { @MainActor in self.bitir(l) }
    }
    nonisolated func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
        Task { @MainActor in self.bitir(nil) }
    }
    private func bitir(_ l: CLLocation?) {
        guard let c = bekleyen else { return }
        bekleyen = nil
        c.resume(returning: l)
    }

    /// Şehir/ilçe adı (CLGeocoder; ağ yoksa nil)
    static func sehirAdi(_ l: CLLocation) async -> String? {
        let p = try? await CLGeocoder().reverseGeocodeLocation(l, preferredLocale: Locale(identifier: "tr_TR")).first
        return p?.administrativeArea ?? p?.locality ?? p?.subAdministrativeArea
    }
}
