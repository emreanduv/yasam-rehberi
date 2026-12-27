// Yaşam Rehberi — saat kadranı parçası (watchOS) ve telefon ana ekran / kilit ekranı widget'ı (iOS): sıradaki vakit ve kalan süre.
// Aynı dosya iki hedefte derlenir: YasamRehberiKomplikasyon (watchOS) ve YasamRehberiWidget (iOS).
// Varsayılan: saatin konumu (otomatik). İstenirse kadrana eklerken bir il seçilir. Vakit hesabı uygulamayla aynı (Vakit.swift).
import WidgetKit
import SwiftUI
import AppIntents
import CoreLocation

// MARK: - Uygulamadan gelen ortak veri (tam tarama, 21 Aralık 2026)
// Uygulama seçili konumu ve dili ortak anahtarlığa yazar (AppDelegate → OrtakVeri). Widget kendi konumunu alamazsa
// (kullanıcı "Uygulamayı veya Widget'ları Kullanırken" izni vermediyse) uygulamanın konumunu kullanır; artık İstanbul'a düşmez.
/// Dile göre metin
func tr(_ t: String, _ e: String) -> String { OrtakVeri.en ? e : t }
let adEN = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
func vakitAdi(_ i: Int) -> String { OrtakVeri.en ? adEN[i] : Vakit.ad[i] }

/// Türkçe saat eki: 12:53'te, 17:46'da, 13:00'te (son okunan sayıya göre)
func saatEki(_ hhmm: String) -> String {
    let p = hhmm.split(separator: ":").compactMap { Int($0) }
    guard p.count == 2 else { return "'de" }
    let n = p[1] != 0 ? p[1] : p[0]
    if n == 0 { return "'da" }
    let b = n % 10
    if b != 0 { return ["", "'de", "'de", "'te", "'te", "'te", "'da", "'de", "'de", "'da"][b] }
    return ["", "'da", "'de", "'da", "'ta", "'de"][n / 10]
}
func saatte(_ hhmm: String) -> String { OrtakVeri.en ? "at \(hhmm)" : hhmm + saatEki(hhmm) }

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
    var yatsi: Int? = nil
}

struct VakitSaglayici: AppIntentTimelineProvider {
    var kalanMod = false
    func placeholder(in context: Context) -> VakitKaydi {
        VakitKaydi(date: .now, ad: vakitAdi(2), saat: "12:53", zaman: .now.addingTimeInterval(2460), ilAdi: "İstanbul", bugun: [370, 457, 773, 932, 1078, 1160], siradaki: 2, kalanMod: kalanMod)
    }
    #if os(watchOS)
    // watchOS'ta kadran ayarı öneri listesinden seçilir. 81 ilin hepsi listelenince iPhone'daki Watch uygulaması
    // listeyi kesiyordu (yalnız A ve B ile başlayan iller görünüyordu; Emre, 21 Aralık 2026). Artık tek seçenek:
    // kadran parçası saatteki Yaşam Rehberi uygulamasının ayarını izler (Konum: otomatik ya da seçilen il).
    func recommendations() -> [AppIntentRecommendation<VakitAyari>] {
        [AppIntentRecommendation(intent: VakitAyari(), description: tr("Saatteki konum ayarına göre", "Follows the watch app's location"))]
    }
    #endif
    func snapshot(for configuration: VakitAyari, in context: Context) async -> VakitKaydi {
        // Galeride konum beklenmez (önizleme boş kalıyordu); kayıtlı/ortak yer ya da İstanbul ile hemen çizilir
        if context.isPreview { return kayit(yer: hizliYer(configuration), an: .now) }
        return kayit(yer: await yer(configuration), an: .now)
    }
    private func hizliYer(_ c: VakitAyari) -> (lat: Double, lon: Double, ad: String) {
        if let il = c.il?.id { let (lat, lon) = Vakit.koord[il - 1]; return (lat, lon, Vakit.il[il - 1]) }
        if let o = OrtakVeri.oku(), let lat = o.lat, let lon = o.lon { return (lat, lon, o.ad ?? tr("Konumum", "My location")) }
        let (lat, lon) = Vakit.koord[33]; return (lat, lon, "İstanbul")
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
        // Uygulamada (telefon) ya da saat uygulamasında il seçildiyse o; seçim yoksa önce widget'ın kendi konumu
        if let o = OrtakVeri.oku(), o.il == true, let lat = o.lat, let lon = o.lon { return (lat, lon, o.ad ?? tr("Konumum", "My location")) }
        if let l = await TekKonum().al() { return await TekKonum.canliYer(l) }
        return await TekKonum.yedekYer()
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
            let gece = Vakit.gunBasi(Vakit.trGun(an)).addingTimeInterval(86400)
            an = min(gece, k.zaman.addingTimeInterval(1))
        }
        return Timeline(entries: kayitlar, policy: .after(an))
    }
    private func kayit(yer: (lat: Double, lon: Double, ad: String), an: Date) -> VakitKaydi {
        let d = Vakit.durum(lat: yer.lat, lon: yer.lon, an)
        let dk = Int((d.zaman.timeIntervalSince(Vakit.gunBasi(Vakit.trGun(d.zaman))) / 60).rounded())
        var liste = d.bugun
        if d.yarin && !kalanMod {
            let g = Vakit.trGun(d.zaman)
            liste = Vakit.hesapla(g.0, g.1, g.2, lat: yer.lat, lon: yer.lon)
        }
        return VakitKaydi(date: an, ad: vakitAdi(d.siradaki), saat: Vakit.hhmm(dk), zaman: d.zaman, ilAdi: yer.ad,
                          bugun: liste, siradaki: d.siradaki, yarin: d.yarin, kalanMod: kalanMod,
                          yatsi: d.bugun.last)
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
                Text(tr("\(kalan) kaldı", "\(kalan) left")).font(.system(size: 20, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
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
    @Environment(\.widgetRenderingMode) private var mod
    /// İçinde bulunulan vakit (ezan vakti uygulamalarındaki gibi): "Şimdi: Güneş vakti · 08:19"
    private var simdi: String {
        let i = k.yarin ? 5 : k.siradaki - 1
        if i < 0 { return tr("Şimdi: Yatsı vakti", "Now: Isha") }
        let dk = k.yarin ? k.yatsi : (k.bugun.count == 6 ? k.bugun[i] : nil)
        let saat = dk.map { " · " + Vakit.hhmm($0) } ?? ""
        return tr("Şimdi: \(vakitAdi(i)) vakti", "Now: \(vakitAdi(i))") + saat
    }
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            // Renkli/şeffaf (iOS 18 renklendirilmiş) ana ekranda bant zemini kalkar, yazı vurgu rengini alır
            Text(k.yarin ? tr("SIRADAKİ · YARIN", "NEXT · TOMORROW") : tr("SIRADAKİ VAKİT", "NEXT PRAYER")).font(.system(size: 10, weight: .heavy)).kerning(1)
                .foregroundStyle(mod == .fullColor ? Color.white : Color.primary).padding(.horizontal, 6).padding(.vertical, 3)
                .background(mod == .fullColor ? Renk.bant : Color.clear).widgetAccentable()
            Text(k.ad).font(.system(size: 28, weight: .bold)).foregroundStyle(mod == .fullColor ? Renk.murekkep : Color.primary).minimumScaleFactor(0.6).lineLimit(1)
            Text(simdi).font(.system(size: 10, weight: .semibold)).foregroundStyle(mod == .fullColor ? Renk.soluk : Color.secondary).lineLimit(1).minimumScaleFactor(0.7)
            Text(saatte(k.saat)).font(.system(size: 13)).foregroundStyle(mod == .fullColor ? Renk.soluk : Color.secondary)
            Spacer(minLength: 0)
            Text(k.zaman, style: .timer).font(.system(size: 24, weight: .bold)).monospacedDigit().foregroundStyle(mod == .fullColor ? Renk.murekkep : Color.primary)
            Text(k.ilAdi).font(.system(size: 10, weight: .semibold)).foregroundStyle(mod == .fullColor ? Renk.soluk : Color.secondary).lineLimit(1)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
    }
}

struct OrtaWidget: View {
    let k: VakitKaydi
    @Environment(\.widgetRenderingMode) private var mod
    var body: some View {
        HStack(spacing: 12) {
            KucukWidget(k: k)
            VStack(spacing: 0) {
                ForEach(0..<6, id: \.self) { i in
                    let on = i == k.siradaki
                    HStack {
                        Text(vakitAdi(i)).font(.system(size: 13, weight: on ? .bold : .regular))
                        Spacer()
                        Text(k.bugun.count == 6 ? Vakit.hhmm(k.bugun[i]) : "--:--").font(.system(size: 13, weight: .bold)).monospacedDigit().lineLimit(1).fixedSize()
                    }
                    .foregroundStyle(mod == .fullColor ? Renk.murekkep : Color.primary)
                    .padding(.horizontal, 8).frame(maxHeight: .infinity)
                    .background(mod != .fullColor ? (on ? Color.primary.opacity(0.18) : Color.clear) : (on ? Renk.altin : (i % 2 == 1 ? Renk.panel.opacity(0.0) : Color.black.opacity(0.04))))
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
        if context.isPreview { completion(placeholder(in: context)); return }   // galeride beklemeden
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

        if let o = OrtakVeri.oku(), o.il == true, let lat = o.lat, let lon = o.lon { return (lat, lon, o.ad ?? tr("Konumum", "My location")) }
        if let l = await TekKonum().al() { return await TekKonum.canliYer(l) }
        return await TekKonum.yedekYer()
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
            let etiket = o.iftar ? tr("İftar", "Iftar") : tr("Sahur", "Suhoor")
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
                    Text(o.iftar ? tr("İftara kalan · \(hedefSaat)", "Until iftar · \(hedefSaat)") : tr("Sahura kalan · \(hedefSaat)", "Until suhoor · \(hedefSaat)")).font(.system(size: 14, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6)
                    Text(o.hedef, style: .timer).font(.system(size: 22, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                    Text(tr("Ramazan'ın \(o.gun). günü · \(k.ilAdi)", "Ramadan day \(o.gun) · \(k.ilAdi)")).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        } else {
            let metin = k.kalanGun.map { tr("Ramazan'a \($0) gün", "\($0) days to Ramadan") } ?? tr("Ramazan", "Ramadan")
            switch aile {
            case .accessoryInline: Text(metin)
            case .accessoryCircular:
                VStack(spacing: -1) {
                    Text(tr("Ramazan", "Ramadan")).font(.system(size: 9, weight: .semibold)).lineLimit(1).minimumScaleFactor(0.6)
                    Text(k.kalanGun.map(String.init) ?? "–").font(.system(size: 18, weight: .bold)).monospacedDigit()
                    Text(tr("gün", "days")).font(.system(size: 9)).opacity(0.75)
                }
            #if os(watchOS)
            case .accessoryCorner:
                Text(k.kalanGun.map(String.init) ?? "–").font(.system(size: 14, weight: .bold)).monospacedDigit()
                    .widgetLabel { Text(tr("Ramazan'a", "To Ramadan")) }
            #endif
            default:
                VStack(alignment: .leading, spacing: 1) {
                    Text(tr("İftar · Sahur", "Iftar · Suhoor")).font(.system(size: 14, weight: .bold))
                    Text(metin).font(.system(size: 18, weight: .bold)).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
                    Text(tr("Ramazan'da geri sayım burada", "Countdown appears in Ramadan")).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(1)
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
        if OrtakVeri.yerSilindi { return nil }
        let m = CLLocationManager()
        self.m = m
        switch m.authorizationStatus {
        case .denied, .restricted, .notDetermined: return nil
        default: break
        }
        #if os(iOS)
        // "Uygulamayı kullanırken" izninde widget ancak kullanıcı widget'lara da izin verdiyse konum alır
        if !m.isAuthorizedForWidgetUpdates { return nil }
        #endif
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

    static func canliYer(_ l: CLLocation) async -> (lat: Double, lon: Double, ad: String) {
        if OrtakVeri.yerSilindi { return await yedekYer() }   // konum beklenirken silinmiş
        let d = UserDefaults.standard
        let lat = l.coordinate.latitude, lon = l.coordinate.longitude
        d.set(lat, forKey: "wSonLat2")
        d.set(lon, forKey: "wSonLon2")
        // Etiketin koordinatını son GPS ölçümünden ayrı tut. Başarısız sorguyu kalıcı olarak saklama.
        if let ad = kayitliAd(lat, lon) { return (lat, lon, ad) }
        if let ad = await sehirAdi(l), !ad.isEmpty {
            if OrtakVeri.yerSilindi { return await yedekYer() }   // ad sorulurken silinmiş
            d.set(["lat": lat, "lon": lon, "ad": ad], forKey: "wIlce3")
            return (lat, lon, ad)
        }
        return (lat, lon, tr("Konumum", "My location"))
    }

    private static func kayitliAd(_ lat: Double, _ lon: Double) -> String? {
        guard let k = UserDefaults.standard.dictionary(forKey: "wIlce3"),
              let x = k["lat"] as? Double, let y = k["lon"] as? Double,
              abs(x - lat) + abs(y - lon) < 0.002 else { return nil }
        return k["ad"] as? String
    }

    /// Uygulama → son GPS → İstanbul
    static func yedekYer() async -> (lat: Double, lon: Double, ad: String) {
        let d = UserDefaults.standard
        if let o = OrtakVeri.oku(), let lat = o.lat, let lon = o.lon {
            if let ad = o.ad, !ad.isEmpty { return (lat, lon, ad) }
            let eskiLat = d.object(forKey: "wOrtakLat3") as? Double, eskiLon = d.object(forKey: "wOrtakLon3") as? Double
            var ad = d.string(forKey: "wOrtakAd3")
            if ad == nil || eskiLat == nil || abs((eskiLat ?? 0) - lat) + abs((eskiLon ?? 0) - lon) > 0.002 {
                ad = await sehirAdi(CLLocation(latitude: lat, longitude: lon))
                if let ad { d.set(ad, forKey: "wOrtakAd3"); d.set(lat, forKey: "wOrtakLat3"); d.set(lon, forKey: "wOrtakLon3") }
            }
            return (lat, lon, ad ?? tr("Konumum", "My location"))
        }
        if let lat = d.object(forKey: "wSonLat2") as? Double, let lon = d.object(forKey: "wSonLon2") as? Double {
            return (lat, lon, kayitliAd(lat, lon) ?? tr("Konumum", "My location"))
        }
        let (lat, lon) = Vakit.koord[33]
        return (lat, lon, tr("İstanbul · konumunu uygulamada seç", "Istanbul · set location in app"))
    }

    /// Şehir/ilçe adı (CLGeocoder; ağ yoksa nil)
    static func sehirAdi(_ l: CLLocation) async -> String? {
        let p = try? await CLGeocoder().reverseGeocodeLocation(l, preferredLocale: Locale(identifier: "tr_TR")).first
        // İlçe önce (ör. Bahçelievler); il merkezinde ilçe yoksa il. Eskiden önce il yazılıyordu: hep "İstanbul" görünüyordu.
        return p?.subAdministrativeArea ?? p?.locality ?? p?.administrativeArea
    }
}
