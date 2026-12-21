// Saat ana ekranı: sıradaki vakit, geri sayım, bugünün vakitleri, tesbihe devam (FM2010 çizgisi)
import SwiftUI
import WidgetKit
import WatchKit

enum Renk {
    static let zemin = Color(red: 0.08, green: 0.09, blue: 0.10)
    static let panel = Color(red: 0.94, green: 0.91, blue: 0.83)
    static let murekkep = Color(red: 0.12, green: 0.14, blue: 0.16)
    static let murekkep2 = Color(red: 0.37, green: 0.34, blue: 0.27)
    static let yesil = Color(red: 0.18, green: 0.49, blue: 0.27)
    static let altin = Color(red: 0.83, green: 0.63, blue: 0.09)
    static let sari = Color(red: 0.91, green: 0.78, blue: 0.40)
    static let kutu = Color(red: 0.16, green: 0.21, blue: 0.25)
    static let soluk = Color(red: 0.60, green: 0.64, blue: 0.67)
}

let zikirler = ["Sübhanallah", "Elhamdülillah", "Allahu Ekber", "Lâ ilâhe illallah", "Estağfirullah", "Salavat"]

struct AnaEkran: View {
    @AppStorage("il") private var il = 34
    @AppStorage("t_n") private var sayi = 0
    @AppStorage("t_h") private var hedef = 33
    @AppStorage("bildirim") private var bildirim = true
    @AppStorage("bildirimOnce") private var once = 0
    @AppStorage("otomatikKonum") private var otomatik = true
    @ObservedObject private var konum = KonumYoneticisi.shared
    @Environment(\.scenePhase) private var faz

    var body: some View {
        NavigationStack {
            TimelineView(.periodic(from: .now, by: 1)) { ctx in
                let yer = Yer.simdiki()
                let d = Vakit.durum(lat: yer.lat, lon: yer.lon, ctx.date)
                ScrollView {
                    VStack(spacing: 6) {
                        NavigationLink { IlSecimi() } label: {
                            Label("\(yer.ad) ›", systemImage: yer.otomatik ? "location.fill" : "mappin")
                                .font(.footnote).foregroundStyle(Renk.soluk)
                        }.buttonStyle(.plain)

                        // Ramazan: iftara / sahura kalan
                        if let o = Vakit.oruc(lat: yer.lat, lon: yer.lon, ctx.date) {
                            VStack(spacing: 0) {
                                Text(o.iftar ? "İFTARA KALAN" : "SAHURA KALAN")
                                    .font(.system(size: 11, weight: .bold)).foregroundStyle(Renk.murekkep)
                                    .frame(maxWidth: .infinity).padding(.vertical, 3).background(Renk.sari)
                                Text("\(o.iftar ? "Akşam" : "İmsak") · \(saat(o.hedef))")
                                    .font(.system(size: 14, weight: .semibold)).foregroundStyle(Renk.murekkep2).padding(.top, 3)
                                Text(kalan(o.hedef, ctx.date))
                                    .font(.system(size: 30, weight: .bold).monospacedDigit()).lineLimit(1).minimumScaleFactor(0.5)
                                    .foregroundStyle(Renk.murekkep)
                                Text("Ramazan'ın \(o.gun). günü").font(.system(size: 11)).foregroundStyle(Renk.murekkep2).padding(.bottom, 5)
                            }
                            .background(Renk.panel).clipShape(RoundedRectangle(cornerRadius: 8))
                        }
                        if let gun = Vakit.diniGun(ctx.date) {
                            Text(gun).font(.system(size: 13, weight: .bold)).foregroundStyle(Renk.sari)
                        }

                        // Sıradaki vakit
                        VStack(spacing: 0) {
                            Text(d.yarin ? "SIRADAKİ · YARIN" : "SIRADAKİ")
                                .font(.system(size: 11, weight: .bold)).foregroundStyle(.white)
                                .frame(maxWidth: .infinity).padding(.vertical, 3).background(Renk.yesil)
                            Text("\(Vakit.ad[d.siradaki]) · \(saat(d.zaman))")
                                .font(.system(size: 17, weight: .bold)).lineLimit(1).minimumScaleFactor(0.6).foregroundStyle(Renk.murekkep).padding(.top, 4)
                            Text(kalan(d.zaman, ctx.date))
                                .font(.system(size: 30, weight: .bold).monospacedDigit()).lineLimit(1).minimumScaleFactor(0.5)
                                .foregroundStyle(Renk.murekkep).padding(.bottom, 6)
                        }
                        .background(Renk.panel).clipShape(RoundedRectangle(cornerRadius: 8))

                        // Bugünün vakitleri
                        VStack(spacing: 0) {
                            ForEach(0..<6, id: \.self) { k in
                                let gecti = d.gunBasi.addingTimeInterval(Double(d.bugun[k]) * 60) <= ctx.date
                                let sira = !d.yarin && k == d.siradaki
                                HStack {
                                    Text(Vakit.ad[k]).lineLimit(1).minimumScaleFactor(0.7)
                                    Spacer(minLength: 4)
                                    Text(Vakit.hhmm(d.bugun[k])).monospacedDigit().lineLimit(1).fixedSize()
                                }
                                .font(.system(size: 14, weight: sira ? .bold : .regular))
                                .foregroundStyle(sira ? Renk.murekkep : gecti ? Renk.soluk : Renk.panel)
                                .padding(.horizontal, 8).padding(.vertical, 3)
                                .background(sira ? Renk.sari : Color.clear)
                            }
                        }

                        NavigationLink { TesbihEkrani() } label: {
                            Text("\(hedef > 0 ? "\(sayi)/\(hedef)" : "\(sayi)")  Tesbih ›")
                                .font(.system(size: 15, weight: .bold)).foregroundStyle(Renk.sari)
                                .frame(maxWidth: .infinity).padding(.vertical, 9)
                                .background(Renk.kutu).clipShape(RoundedRectangle(cornerRadius: 8))
                        }.buttonStyle(.plain)

                        NavigationLink { KibleEkrani() } label: {
                            Label("Kıble", systemImage: "location.north.circle")
                                .font(.system(size: 15, weight: .bold)).foregroundStyle(Renk.sari)
                                .frame(maxWidth: .infinity).padding(.vertical, 9)
                                .background(Renk.kutu).clipShape(RoundedRectangle(cornerRadius: 8))
                        }.buttonStyle(.plain)

                        Toggle(isOn: $bildirim) {
                            Text("Ezan bildirimi").font(.system(size: 14, weight: .bold)).foregroundStyle(Renk.panel)
                        }
                        .tint(Renk.yesil)
                        .padding(.horizontal, 4)

                        if bildirim {
                            Picker(selection: $once) {
                                Text("Kapalı").tag(0)
                                Text("5 dk önce").tag(5)
                                Text("10 dk önce").tag(10)
                                Text("15 dk önce").tag(15)
                                Text("30 dk önce").tag(30)
                            } label: {
                                Text("Ezandan önce").font(.system(size: 13, weight: .semibold)).foregroundStyle(Renk.panel)
                            }
                            .padding(.horizontal, 4)
                        }

                        Text("Bir Mr. Anduv! yapımıdır.").font(.system(size: 11)).foregroundStyle(Renk.altin)
                    }
                }
            }
            .background(Renk.zemin)
        }
        // Konumu tazele (uygulama her öne geldiğinde)
        .onAppear { konum.guncelle() }
        .onChange(of: faz) { f in if f == .active { konum.guncelle() } }
        // Saatin kendi ezan bildirimleri: konum, il ya da ayar değişince yeniden kurulur
        .task(id: "\(il)-\(bildirim)-\(once)-\(otomatik)-\(konum.surum)") {
            let y = Yer.simdiki()
            // Kadran parçası saatteki ayarı izlesin (seçilen il ya da saatin konumu)
            if OrtakVeri.yaz(.init(lat: y.lat, lon: y.lon, dil: nil, ad: y.ad, il: !y.otomatik)) { WidgetCenter.shared.reloadAllTimelines() }
            await SaatBildirim.kur(lat: y.lat, lon: y.lon, yerAdi: y.ad, acik: bildirim, once: once)
        }
    }

    private func saat(_ t: Date) -> String {
        Vakit.hhmm(Int((t.timeIntervalSince(Vakit.gunBasi(Vakit.trGun(t))) / 60).rounded()))
    }
    private func kalan(_ t: Date, _ now: Date) -> String {
        let s = max(0, Int(t.timeIntervalSince(now)))
        return String(format: "%02d:%02d:%02d", s / 3600, (s % 3600) / 60, s % 60)
    }
}

struct TesbihEkrani: View {
    @AppStorage("t_n") private var sayi = 0
    @AppStorage("t_h") private var hedef = 33
    @AppStorage("t_z") private var zikir = 0

    var body: some View {
        VStack(spacing: 6) {
            Button { zikir = (zikir + 1) % zikirler.count; sayi = 0 } label: {
                Text("\(zikirler[zikir % zikirler.count]) ›").font(.system(size: 14, weight: .bold)).foregroundStyle(Renk.sari)
            }.buttonStyle(.plain)

            Button(action: say) {
                VStack(spacing: 2) {
                    Text("\(sayi)").font(.system(size: 40, weight: .bold).monospacedDigit()).foregroundStyle(Renk.murekkep)
                    Text(hedef > 0 ? (sayi >= hedef ? "Tamam" : "/ \(hedef)") : "sınırsız")
                        .font(.system(size: 12)).foregroundStyle(Renk.murekkep2)
                }
                .frame(width: 110, height: 110)
                .background(Circle().fill(Renk.panel))
                .overlay(Circle().stroke(Renk.altin, lineWidth: 5))
            }
            .buttonStyle(.plain)
            .simultaneousGesture(LongPressGesture(minimumDuration: 0.8).onEnded { _ in
                sayi = 0; WKInterfaceDevice.current().play(.click)
            })

            Text("Uzun bas: sıfırla").font(.system(size: 10)).foregroundStyle(Renk.soluk)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Renk.zemin)
    }

    private func say() {
        if hedef > 0 && sayi >= hedef { sayi = 0; return }
        sayi += 1
        WKInterfaceDevice.current().play(hedef > 0 && sayi == hedef ? .success : .click)
    }
}

struct IlSecimi: View {
    @AppStorage("il") private var il = 34
    @AppStorage("otomatikKonum") private var otomatik = true
    @Environment(\.dismiss) private var dismiss
    private let sirali = (1...81).sorted {
        Vakit.il[$0 - 1].compare(Vakit.il[$1 - 1], locale: Locale(identifier: "tr_TR")) == .orderedAscending
    }

    var body: some View {
        List {
            Toggle(isOn: $otomatik) {
                Label("Konumum (otomatik)", systemImage: "location.fill")
            }
            .tint(Renk.yesil)
            .onChange(of: otomatik) { acik in if acik { KonumYoneticisi.shared.guncelle() } }
            Section(otomatik ? "Konum izni yoksa kullanılacak il" : "İl") {
                ForEach(sirali, id: \.self) { no in
                    Button { il = no; if !otomatik { dismiss() } } label: {
                        HStack {
                            Text(Vakit.il[no - 1]).foregroundStyle(no == il ? Renk.sari : Renk.panel)
                            if no == il { Spacer(); Image(systemName: "checkmark").foregroundStyle(Renk.sari) }
                        }
                    }
                }
            }
        }
        .navigationTitle("İl seç")
    }
}
