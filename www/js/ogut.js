// Günün öğüdü: "gir, işle" angaryası yerine yol gösteren, sebebini söyleyen tek bir öğüt.
// Emre (12 Aralık 2026): "su iç, ibadet saati, meditasyon zamanı, sağlığına dikkat et, dengeli beslen gibi doğru
// yönlendirmeler; bugün sebze ağırlıklı ye desin ama sebep de sunsun."
// Kaynaklar genel sağlık rehberleridir (DSÖ, Sağlık Bakanlığı Türkiye Beslenme Rehberi TÜBER); tıbbi tavsiye değildir.
// Seçim: Sofra'da dünün kaydı varsa ona göre (lif, su, adım), Ramazan'da oruca göre, yoksa günün sırasına göre.

const O = (k, tr, en) => ({ k, tr, en });

// [başlık, öğüt, neden, kaynak]
export const OGUTLER = [
  // Beslenme
  O("sebze", ["Bugün sebze ağırlıklı ye", "Öğünlerinden ikisinde tabağın yarısını sebzeye ayır; çorba, salata, zeytinyağlı ya da haşlama.", "Sebze lif, potasyum ve vitamin getirir; lif kan şekerini yavaşlatır, tok tutar, bağırsağı çalıştırır. Günde en az 400 g sebze ve meyve önerilir.", "DSÖ, Sağlıklı beslenme"],
    ["Make today vegetable-heavy", "In two meals, fill half the plate with vegetables: soup, salad, olive-oil dishes or steamed.", "Vegetables bring fibre, potassium and vitamins; fibre slows blood sugar, keeps you full and keeps digestion moving. At least 400 g of fruit and vegetables a day is recommended.", "WHO, Healthy diet"]),
  O("baklagil", ["Haftada iki gün baklagil", "Bugün mercimek, nohut ya da kuru fasulyeye yer aç; yanına bulgur ya da tam tahıl.", "Baklagil hem protein hem lif kaynağıdır; tahılla birlikte yenince proteini tamamlanır, kırmızı etin yerini ucuza tutar.", "Sağlık Bakanlığı, TÜBER"],
    ["Legumes twice a week", "Make room for lentils, chickpeas or beans today, with bulgur or a whole grain.", "Legumes give both protein and fibre; with a grain the protein becomes complete, and they stand in for red meat cheaply.", "Turkish Dietary Guidelines (TÜBER)"]),
  O("tuz", ["Tuzu masadan kaldır", "Yemeği tatmadan tuzlama; turşu, salamura ve hazır çorbayı bugün azalt.", "Günlük tuz 5 g'ı (bir çay kaşığı) aşmamalı; fazlası tansiyonu yükseltir. Türkiye'de ortalama tüketim bunun neredeyse iki katı.", "DSÖ; Sağlık Bakanlığı"],
    ["Take the salt off the table", "Don't salt before tasting; cut down on pickles, brined foods and instant soups today.", "Daily salt should stay under 5 g (one teaspoon); more raises blood pressure.", "WHO"]),
  O("seker", ["Şekerli içeceğe ara ver", "Bugün gazoz ve paket meyve suyu yerine su, ayran ya da şekersiz çay.", "Eklenmiş şeker günlük enerjinin %10'unu geçmemeli; içecekteki şeker tok tutmadan kalori ekler.", "DSÖ, Şeker rehberi"],
    ["Pause sugary drinks", "Today choose water, ayran or unsweetened tea over soda and boxed juice.", "Added sugar should stay under 10% of daily energy; sugar in drinks adds calories without filling you.", "WHO, Sugars guideline"]),
  O("kahvalti", ["Kahvaltıda protein", "Yumurta, peynir ya da yoğurt; yanında domates, salatalık ve bir dilim tam buğday.", "Proteinli kahvaltı öğlene kadar tok tutar, ara öğünde şekerli atıştırmayı azaltır.", "Sağlık Bakanlığı, TÜBER"],
    ["Protein at breakfast", "Eggs, cheese or yogurt, with tomato, cucumber and a slice of whole wheat.", "A protein breakfast keeps you full till noon and cuts sugary snacking.", "Turkish Dietary Guidelines (TÜBER)"]),
  O("yavas", ["Yavaş ye", "Bugün her öğünü en az 20 dakikaya yay; lokmaları küçük al, çatalı ara ara bırak.", "Tokluk sinyali beyne yaklaşık 20 dakikada ulaşır; hızlı yiyen, doymadan fazlasını yer.", "Beslenme bilimi, genel kabul"],
    ["Eat slowly", "Stretch each meal to at least 20 minutes; small bites, put the fork down now and then.", "The fullness signal takes about 20 minutes to reach the brain; fast eaters eat more before feeling full.", "General nutrition science"]),
  O("tamtahil", ["Beyaz yerine tam tahıl", "Bugün ekmek, pilav ya da makarnanın birini tam buğday ya da bulgurla değiştir.", "Tam tahıl lifini korur; kan şekeri daha yavaş yükselir, uzun süre tok tutar.", "DSÖ; TÜBER"],
    ["Whole grain instead of white", "Swap one of bread, rice or pasta for whole wheat or bulgur today.", "Whole grains keep their fibre; blood sugar rises more slowly and you stay full longer.", "WHO; TÜBER"]),
  O("meyve", ["Tatlı yerine meyve", "Tatlı isteği gelince bir avuç mevsim meyvesi ya da birkaç kuru kayısı.", "Meyve şekerini lif ve vitaminle birlikte getirir; tatlı krizini daha az kaloriyle bastırır.", "DSÖ, Sağlıklı beslenme"],
    ["Fruit instead of dessert", "When a sweet craving comes, have a handful of seasonal fruit or a few dried apricots.", "Fruit brings its sugar with fibre and vitamins and calms a craving with fewer calories.", "WHO, Healthy diet"]),
  O("aksam", ["Akşam hafif, erken", "Akşam yemeğini yatmadan en az 2–3 saat önce bitir; çorba ve sebze ağırlıklı tut.", "Geç ve ağır akşam yemeği reflü ve uyku kalitesini bozar; hafif akşam ertesi sabaha zinde başlatır.", "Genel sağlık önerisi"],
    ["Light and early dinner", "Finish dinner at least 2–3 hours before bed; keep it to soup and vegetables.", "Late, heavy dinners worsen reflux and sleep; a light evening means a fresher morning.", "General health advice"]),
  O("ucte", ["Ölçülü ye", "Bugün her öğünde tabağa bir kez al, ikinciye uzanmadan önce on dakika bekle.", "Tokluk sinyali geç gelir; ikinci tabağa uzanmadan beklemek çoğu zaman doyduğunu fark ettirir. Ölçülü yemek sofra kültürümüzün de eski öğüdüdür.", "Beslenme bilimi, genel kabul"],
    ["Eat in moderation", "Take one helping per meal today; wait ten minutes before reaching for a second.", "Fullness arrives late; waiting before a second helping often shows you are already full. Moderation is old table wisdom in our culture too.", "General nutrition science"]),
  // Su
  O("su", ["Suyu güne yay", "Uyanınca bir bardak, her öğünde bir bardak, öğle ve ikindi arasında iki bardak.", "Hafif susuzluk bile dikkat ve enerjiyi düşürür; yetişkin için günde yaklaşık 2–2,5 litre sıvı önerilir, bir kısmı yemekten gelir.", "Sağlık Bakanlığı, TÜBER"],
    ["Spread water through the day", "A glass on waking, one with each meal, two between noon and afternoon.", "Even mild dehydration lowers focus and energy; adults need about 2–2.5 litres of fluid a day, part of it from food.", "TÜBER"]),
  O("susuzluk", ["Acıktım sanınca önce su", "Öğün arasında acıkınca önce bir bardak su iç, on dakika bekle.", "Susuzluk çoğu zaman açlıkla karışır; su içince gereksiz atıştırma azalır.", "Genel sağlık önerisi"],
    ["Water before you snack", "When hungry between meals, drink a glass of water and wait ten minutes.", "Thirst is often mistaken for hunger; drinking first cuts needless snacking.", "General health advice"]),
  // Hareket
  O("yuruyus", ["Yemekten sonra 10 dakika yürü", "Bugün öğle ya da akşam yemeğinden sonra kısa bir yürüyüş.", "Yemek sonrası yürüyüş kan şekerinin yükselişini yumuşatır; haftada 150 dakika orta tempolu hareket önerilir.", "DSÖ, Fiziksel aktivite"],
    ["Walk 10 minutes after a meal", "Take a short walk after lunch or dinner today.", "A walk after eating softens the blood-sugar rise; 150 minutes of moderate activity a week is recommended.", "WHO, Physical activity"]),
  O("merdiven", ["Merdiveni seç", "Bugün asansör yerine bir iki kat merdiven; otobüsten bir durak önce in.", "Gün içine serpilen küçük hareketler toplanır; uzun oturmanın zararını azaltır.", "DSÖ, Fiziksel aktivite"],
    ["Take the stairs", "Today choose a flight or two of stairs over the lift; get off one stop early.", "Small bits of movement add up and cut the harm of long sitting.", "WHO, Physical activity"]),
  O("otur", ["Her saat bir kalk", "Masa başındaysan her saat iki dakika kalk, esne, birkaç adım at.", "Uzun süre kesintisiz oturmak dolaşımı yavaşlatır; kısa molalar bel ve boynu da rahatlatır.", "DSÖ, Hareketsiz davranış"],
    ["Stand up every hour", "At a desk, stand for two minutes each hour, stretch, take a few steps.", "Sitting for long unbroken stretches slows circulation; short breaks ease the back and neck.", "WHO, Sedentary behaviour"]),
  O("esne", ["Sabah beş dakika esne", "Uyanınca boyun, omuz ve bel için beş dakikalık hafif esneme.", "Esneme kasları ısıtır, eklem hareketini açar; güne tutuk değil rahat başlarsın.", "Genel sağlık önerisi"],
    ["Five minutes of morning stretch", "On waking, gentle stretches for neck, shoulders and back.", "Stretching warms muscles and frees joints so the day starts loose, not stiff.", "General health advice"]),
  // Uyku
  O("uyku", ["Bu gece 7 saat uyu", "Yatma saatini bugünden belirle; yatmadan bir saat önce ekranı bırak.", "Yetişkinler için en az 7 saat uyku önerilir; az uyku iştahı artırır, tatlı isteğini kabartır.", "Uyku tıbbı dernekleri (AASM)"],
    ["Sleep 7 hours tonight", "Set a bedtime today; put screens away an hour before.", "Adults need at least 7 hours; short sleep raises appetite and sugar cravings.", "Sleep medicine societies (AASM)"]),
  O("isik", ["Sabah gün ışığı", "Bugün sabah 10 dakika açık havada ya da pencere önünde ol.", "Sabah ışığı iç saati ayarlar; akşam uykunun zamanında gelmesine yardım eder.", "Uyku bilimi, genel kabul"],
    ["Morning daylight", "Spend 10 minutes outdoors or by a window this morning.", "Morning light sets the body clock and helps sleep come on time at night.", "General sleep science"]),
  O("kafein", ["Çay ve kahveye öğleden sonra sınır", "İkindiden sonra koyu çay ve kahve yerine bitki çayı ya da su.", "Kafeinin etkisi saatlerce sürer; geç saatte içilince uykuyu hafifletir.", "Uyku bilimi, genel kabul"],
    ["Cap tea and coffee in the afternoon", "After mid-afternoon, swap strong tea and coffee for herbal tea or water.", "Caffeine lasts for hours; late cups make sleep lighter.", "General sleep science"]),
  // Nefes, sükûnet, tefekkür
  O("nefes", ["Bir dakika nefes", "Dört sayıda al, dört sayıda tut, altı sayıda ver; beş kez tekrarla.", "Yavaş ve uzun nefes vermek sakinleştirir; yoğun bir günün ortasında zihni toparlar.", "Nefes egzersizi, genel kabul"],
    ["One minute of breathing", "In for four, hold for four, out for six; repeat five times.", "Slow, long exhales calm the body and gather the mind in a busy day.", "General breathing practice"]),
  O("sessiz", ["Vakitte beş dakika sessizlik", "Bugün bir vakit girdiğinde telefonu bir kenara bırak, beş dakika sessiz kal.", "Günün içine serpilmiş kısa duraklar dikkati tazeler; namaz vakitleri buna doğal bir ritim verir.", "Yaşam Rehberi"],
    ["Five quiet minutes at prayer time", "When a prayer time comes today, set the phone aside and sit quietly for five minutes.", "Short pauses spread through the day refresh attention; prayer times give a natural rhythm.", "Yaşam Rehberi"]),
  O("tefekkur", ["Akşam tefekkürü", "Yatmadan önce günün iyi giden üç şeyini düşün ya da bir kâğıda yaz.", "Güne şükürle bakmak zihni sakinleştirir, uykuya daha huzurlu geçirir.", "Pozitif psikoloji, genel kabul"],
    ["Evening reflection", "Before bed, think of or write down three things that went well today.", "Ending the day in gratitude calms the mind and eases you into sleep.", "General positive psychology"]),
  O("ekran", ["Ekransız bir saat", "Bugün yemekte ya da akşam bir saat telefonu başka odada bırak.", "Sürekli bildirim dikkati parçalar; ekransız saat hem sohbeti hem iştahı dengeler.", "Genel sağlık önerisi"],
    ["One screen-free hour", "Today leave the phone in another room for an hour, at a meal or in the evening.", "Constant notifications scatter attention; a screen-free hour steadies talk and appetite.", "General health advice"]),
  O("aile", ["Sofrayı paylaş", "Bugün bir öğünü ailenle ya da bir dostunla, ekransız ye.", "Birlikte yenen yemek daha yavaş yenir, daha çok konuşulur; yalnızlık da sağlığı yorar.", "Genel sağlık önerisi"],
    ["Share a meal", "Eat one meal today with family or a friend, screens away.", "Shared meals are eaten slower with more talk; loneliness wears on health too.", "General health advice"]),
  O("gunes", ["Gün ışığında yürü", "Öğle arasında 15 dakika açık havada yürü.", "Güneş D vitamini yapımına yardım eder; açık hava ve yürüyüş ruh hâlini de iyileştirir.", "Genel sağlık önerisi"],
    ["Walk in daylight", "Take a 15-minute walk outdoors at lunchtime.", "Sunlight helps the body make vitamin D; fresh air and walking lift the mood too.", "General health advice"]),
];

// Ramazan öğütleri (hicri 9. ay)
const RAMAZAN = [
  O("r-sahur", ["Sahuru atlama", "Sahurda yumurta, peynir, yoğurt, tam buğday ve bolca su; tuzlu ve kızartmadan uzak dur.", "Protein ve lif açlığı geciktirir; tuz ve kızartma gün içinde susatır.", "Sağlık Bakanlığı, Ramazan beslenmesi"],
    ["Don't skip suhoor", "At suhoor eat eggs, cheese, yogurt, whole wheat and plenty of water; avoid salty and fried food.", "Protein and fibre delay hunger; salt and frying make you thirsty during the day.", "Turkish Ministry of Health"]),
  O("r-iftar", ["İftara hafif başla", "Su ve çorbayla aç, on dakika ara ver, sonra ana yemek; tatlıyı iftardan birkaç saat sonraya bırak.", "Uzun açlıktan sonra mide yavaş açılır; hızlı ve ağır iftar şişkinlik ve kan şekeri dalgası yapar.", "Sağlık Bakanlığı, Ramazan beslenmesi"],
    ["Open the fast gently", "Start with water and soup, pause ten minutes, then the main dish; leave dessert for a few hours later.", "After a long fast the stomach opens slowly; a quick heavy iftar brings bloating and a sugar spike.", "Turkish Ministry of Health"]),
  O("r-su", ["Suyu iftardan sahura yay", "İftarda iki bardak, sonra saatte bir bardak, sahurda iki bardak.", "Oruçta gün boyu su yok; içilecek su bu aralığa yayılınca ertesi gün daha az susarsın.", "Sağlık Bakanlığı, Ramazan beslenmesi"],
    ["Spread water from iftar to suhoor", "Two glasses at iftar, then one an hour, two at suhoor.", "With no water all day, spreading it across the night means less thirst tomorrow.", "Turkish Ministry of Health"]),
];

const dk = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const gunNo = (d) => Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(2026, 0, 1)) / 864e5);

// Sofra'nın dünkü kaydına bak (yalnız telefonda; Sofra kullanılmıyorsa null)
function dunkuSofra(gun) {
  try {
    const S = JSON.parse(localStorage.getItem("sofra.v1") || "null");
    const oz = JSON.parse(localStorage.getItem("_sofra-ozet") || "null");
    if (!S || !S.days) return null;
    const d = new Date(gun); d.setDate(d.getDate() - 1);
    const g = S.days[dk(d)];
    if (!g) return null;
    const items = Object.values(g.meals || {}).flat();
    const top = (k) => items.reduce((a, i) => a + (+i[k] || 0), 0);
    return { kayitli: items.length > 0, kcal: top("kcal"), lif: top("fib"), su: +g.water || 0, adim: +g.steps || 0,
      suHedef: (oz && oz.suHedef) || 2000, adimHedef: (oz && oz.adimHedef) || 8000 };
  } catch { return null; }
}

/** Günün öğüdü: { k, baslik, ogut, neden, kaynak, kisisel } — dil "tr" | "en" */
export function gununOgudu(gun = new Date(), { dil = "tr", ramazan = false } = {}) {
  const sec = (o, ek) => { const [b, ogut, neden, kaynak] = o[dil] || o.tr; return { k: o.k, baslik: b, ogut, neden: ek ? `${ek} ${neden}` : neden, kaynak, kisisel: !!ek }; };
  const n = gunNo(gun);
  if (ramazan) return sec(RAMAZAN[((n % RAMAZAN.length) + RAMAZAN.length) % RAMAZAN.length]);
  const s = dunkuSofra(gun);
  const bul = (k) => OGUTLER.find((o) => o.k === k);
  const en = dil === "en";
  if (s && s.kayitli && s.kcal > 600 && s.lif < 18)
    return sec(bul("sebze"), en ? `Yesterday's log had about ${Math.round(s.lif)} g of fibre; 25–30 g is recommended.` : `Dünkü kaydında lif yaklaşık ${Math.round(s.lif)} g; günde 25–30 g önerilir.`);
  if (s && s.su > 0 && s.su < s.suHedef * 0.6)
    return sec(bul("su"), en ? `Yesterday you drank about ${(s.su / 1000).toFixed(1)} L of your ${(s.suHedef / 1000).toFixed(1)} L.` : `Dün ${(s.suHedef / 1000).toFixed(1)} L hedefinin ${(s.su / 1000).toFixed(1)} L'sini içmişsin.`);
  if (s && s.adim > 0 && s.adim < s.adimHedef * 0.5)
    return sec(bul("yuruyus"), en ? `Yesterday you took about ${s.adim.toLocaleString("en-GB")} steps.` : `Dün yaklaşık ${s.adim.toLocaleString("tr-TR")} adım atmışsın.`);
  return sec(OGUTLER[((n * 7) % OGUTLER.length + OGUTLER.length) % OGUTLER.length]);
}

// ─── Gün içi molalar: beden ve zihin için kısa hatırlatmalar ─────────────────────────────────────────
// Emre (12 Aralık 2026): "ayağa kalk, yürü, temiz hava al… uygulama tam bir sağlıklı yaşam rehberine dönüşsün,
// hem mental hem fiziksel sağlık için hatırlatsın." Her hatırlatma ne yapılacağını ve kısaca nedenini söyler;
// "uygulamaya gir, işle" demez. Günün saatine göre seçilir, namaz vakitlerine denk getirilmez.
// [başlık, metin] TR / EN; z: sabah | gun | ikindi | aksam; r: Ramazan gündüzünde uygun mu (yeme-içme yok)
const M = (z, r, tr, en) => ({ z, r, tr, en });
export const MOLALAR = [
  M("sabah", 1, ["Güne esneyerek başla", "Boyun, omuz ve bel için iki dakika hafif esneme; kaslar ısınır, gün tutuk değil rahat başlar."], ["Start with a stretch", "Two minutes of gentle neck, shoulder and back stretches; the day starts loose, not stiff."]),
  M("sabah", 1, ["Perdeyi aç, ışığa çık", "Sabah ışığı iç saati ayarlar; akşam uykun zamanında gelir. Beş dakika pencere önü ya da balkon."], ["Open the curtains", "Morning light sets your body clock so sleep comes on time tonight. Five minutes by a window or outside."]),
  M("sabah", 1, ["Bugünün tek işi", "Günün en önemli tek işini şimdi belirle; zihin dağınıklığı azalır, akşam içi rahat olur."], ["Today's one thing", "Pick the single most important task of the day now; less mental clutter, an easier evening."]),
  M("gun", 1, ["Kalk, beş dakika yürü", "Uzun oturmak dolaşımı yavaşlatır. Kalk, koridorda ya da dışarıda beş dakika yürü."], ["Stand up, walk five minutes", "Long sitting slows circulation. Get up and walk for five minutes."]),
  M("gun", 1, ["Temiz hava al", "Pencereyi aç ya da dışarı çık; birkaç derin nefes. Taze hava ve kısa mola dikkati tazeler."], ["Get some fresh air", "Open a window or step outside for a few deep breaths. Fresh air and a short break refresh attention."]),
  M("gun", 1, ["Gözlerini dinlendir", "20-20-20: ekrandan kalk, 20 saniye boyunca uzağa (6 metre) bak. Göz yorgunluğu ve baş ağrısı azalır."], ["Rest your eyes", "20-20-20: look 20 feet (6 m) away for 20 seconds. Less eye strain and fewer headaches."]),
  M("gun", 1, ["Omuzlarını bırak", "Omuzlarını kulağa kaldır, üç saniye tut, bırak; üç kez. Masa başı gerginliği çözülür."], ["Drop your shoulders", "Lift shoulders to your ears, hold three seconds, release; three times. Desk tension eases."]),
  M("gun", 1, ["Duruşunu düzelt", "Sırtını yasla, ekranı göz hizasına al, ayaklar yere bassın. Bel ve boyun ağrısını önler."], ["Fix your posture", "Back against the chair, screen at eye level, feet flat. Prevents back and neck pain."]),
  M("gun", 0, ["Bir bardak su", "Hafif susuzluk bile dikkati düşürür; masana bir bardak su koy."], ["A glass of water", "Even mild dehydration dulls focus; put a glass of water on your desk."]),
  M("gun", 1, ["Merdivenden in", "Bir sonraki inişte asansör yerine merdiven. Gün içine serpilen küçük hareketler toplanır."], ["Take the stairs", "Next time, stairs instead of the lift. Small movements add up."]),
  M("ikindi", 1, ["Bir dakika nefes", "Dört sayıda al, dört tut, altı sayıda ver; beş kez. Uzun nefes vermek sakinleştirir, öğleden sonra yorgunluğunu alır."], ["One minute of breathing", "In for four, hold four, out for six; five times. Long exhales calm you and lift the afternoon slump."]),
  M("ikindi", 1, ["Kalk, esne, yürü", "İkindi durgunluğu çoğu zaman hareketsizliktendir. İki dakika esne, birkaç dakika yürü."], ["Stand, stretch, walk", "The afternoon slump is often just stillness. Stretch two minutes, walk a few."]),
  M("ikindi", 0, ["Atıştırmadan önce su", "Acıktığını hissediyorsan önce bir bardak su iç, on dakika bekle; susuzluk açlıkla karışır."], ["Water before a snack", "Feeling peckish? Drink a glass of water and wait ten minutes; thirst masquerades as hunger."]),
  M("ikindi", 1, ["Bildirimleri sustur", "Yarım saat bildirimleri kapat, tek işe odaklan. Sürekli bölünmek zihni yorar."], ["Silence notifications", "Mute notifications for half an hour and focus on one task. Constant interruptions tire the mind."]),
  M("ikindi", 1, ["Gün ışığında yürü", "Hava açıksa on dakika dışarıda yürü; gün ışığı ve hareket ruh hâlini iyileştirir."], ["Walk in daylight", "If it's bright, walk outside for ten minutes; daylight and movement lift your mood."]),
  M("aksam", 1, ["Bir yakınını ara", "Bugün bir dostunu ya da büyüğünü ara, hâlini sor. Yakın ilişkiler ruh sağlığının en güçlü dayanağıdır."], ["Call someone close", "Call a friend or an elder today and ask how they are. Close relationships are a strong support for mental health."]),
  M("aksam", 1, ["Ekranı bırak", "Yatmadan bir saat önce telefonu başka odaya koy; ekran ışığı uykuyu geciktirir."], ["Put the screen away", "An hour before bed, leave the phone in another room; screen light delays sleep."]),
  M("aksam", 1, ["Günün üç güzel şeyi", "Bugün iyi giden üç şeyi düşün ya da yaz. Şükürle bakmak zihni sakinleştirir."], ["Three good things", "Think of or write down three things that went well today. Gratitude calms the mind."]),
  M("aksam", 1, ["Akşam yürüyüşü", "Akşam yemeğinden sonra on dakika yürü; sindirime ve uykuya iyi gelir."], ["Evening walk", "Walk ten minutes after dinner; it helps digestion and sleep."]),
  M("aksam", 1, ["Yarını hafiflet", "Yarın için üç kısa not al, sonra bırak. Yapılacaklar kâğıtta durunca zihin dinlenir."], ["Lighten tomorrow", "Jot three notes for tomorrow, then let go. With tasks on paper, the mind rests."]),
  M("aksam", 1, ["Sessiz beş dakika", "Telefonu bir kenara bırak, beş dakika sessizce otur ya da camdan bak. Gün sindirilir."], ["Five quiet minutes", "Set the phone aside and sit quietly for five minutes. Let the day settle."]),
];

const MOLA_SAAT = { 2: [11, 16], 4: [10.5, 13, 15.5, 18], 6: [10, 11.5, 13.5, 15, 16.5, 19] };
const zaman = (h) => (h < 12 ? "sabah" : h < 15 ? "gun" : h < 18 ? "ikindi" : "aksam");

/** Bir günün molaları: [{at, title, body}] — vakitler (Date[]) ±20 dk'ya denk gelirse 25 dk kaydırılır */
export function molaPlani(gun, { adet = 4, dil = "tr", ramazan = false, vakitler = [] } = {}) {
  const saatler = MOLA_SAAT[adet] || MOLA_SAAT[4], n = gunNo(gun), out = [], kullanilan = new Set();
  saatler.forEach((h, i) => {
    const at = new Date(gun); at.setHours(Math.floor(h), Math.round((h % 1) * 60), 0, 0);
    for (let k = 0; k < 3 && vakitler.some((v) => Math.abs(v - at) < 20 * 60000); k++) at.setMinutes(at.getMinutes() + 25);
    const z = zaman(at.getHours() + at.getMinutes() / 60);
    const havuz = MOLALAR.filter((m) => m.z === z && (!ramazan || m.r) && !kullanilan.has(m));
    const m = havuz[(n * 5 + i * 3) % havuz.length]; kullanilan.add(m);
    const [title, body] = m[dil] || m.tr;
    out.push({ at, title, body });
  });
  return out;
}
