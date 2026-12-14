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
  O("kuvvet", ["Haftada iki gün kuvvet", "Bugün beş dakika: duvara dayanarak şınav, sandalyeden kalk-otur, kısa plank; her birinden iki tur.", "Yürüyüşün yanında kas güçlendirme de gerekir; kemik ve eklemi korur, yaşla gelen güç kaybını yavaşlatır. Haftada en az iki gün önerilir.", "DSÖ, Fiziksel aktivite"],
    ["Strength twice a week", "Five minutes today: wall push-ups, sit-to-stands from a chair, a short plank; two rounds each.", "Besides walking you need muscle-strengthening; it protects bones and joints and slows age-related loss of strength. At least two days a week is recommended.", "WHO, Physical activity"]),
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

// ─── Günlük yol: namaz vakitlerine yaslanan gün akışı (beden, zihin, ruh) ───────────────────────────────
// Emre (14 Aralık 2026): "bildirimleri takip edip uygulamak yeterli olsun; iyi bir Müslüman, sağlıklı, huzurlu,
// kendiyle ve çevresiyle barışık bir insan." Gün, namaz vakitleri etrafında kurulur: her hatırlatma ne yapılacağını
// ve kısaca nedenini söyler, uygulamaya girip bir şey işlemeyi istemez. Uydurma ayet/hadis yok; ayet yalnız
// uygulamadaki meal verisinden, kaynağıyla (app.js "Günün ayeti").
// [başlık, metin] TR / EN; r: Ramazan gündüzü uygun mu (yeme-içme yok)
const Y = (r, tr, en) => ({ r, tr, en });
export const YOL = {
  sabah: [
    Y(1, ["Güne bir niyetle başla", "Bugün kime iyilik edeceğini, neyi güzel yapacağını bir cümleyle belirle. Niyet, günün pusulasıdır."], ["Start the day with an intention", "Decide in one sentence what good you will do today. Intention is the compass of the day."]),
    Y(1, ["Perdeyi aç, ışığa çık", "Sabah ışığı iç saati ayarlar; akşam uykun zamanında gelir. Beş dakika pencere önü ya da balkon."], ["Open the curtains", "Morning light sets your body clock so sleep comes on time tonight."]),
    Y(1, ["İki dakika esne", "Boyun, omuz ve bel için hafif esneme; kaslar ısınır, gün tutuk değil rahat başlar."], ["Two minutes of stretching", "Gentle neck, shoulder and back stretches; the day starts loose, not stiff."]),
    Y(1, ["Beş dakika güç", "Duvara dayanarak 10 şınav, 10 çömelme, 20 saniye plank. Kas gücü yaşla azalır; haftada iki gün yeter."], ["Five minutes of strength", "10 wall push-ups, 10 squats, a 20-second plank. Muscle strength fades with age; twice a week is enough."]),
    Y(0, ["Güzel bir kahvaltı", "Yumurta, peynir, zeytin, domates, tam tahıllı ekmek; gün boyu enerji dengede kalır, öğlene kadar acıkmazsın."], ["A proper breakfast", "Eggs, cheese, olives, tomato, wholegrain bread keep your energy steady until noon."]),
  ],
  ogle: [
    Y(1, ["Namazdan sonra on dakika yürü", "Öğle yemeği sonrası kısa yürüyüş kan şekerini dengeler, öğleden sonra uykusunu azaltır."], ["Walk ten minutes", "A short walk after lunch steadies blood sugar and cuts the afternoon slump."]),
    Y(0, ["Tabağın yarısı sebze", "Öğle tabağının yarısı sebze, çeyreği protein, çeyreği tahıl olsun; tok tutar, yormaz."], ["Half the plate vegetables", "Half vegetables, a quarter protein, a quarter grains: filling, not heavy."]),
    Y(0, ["Yavaş ye", "Lokmaları iyice çiğne, çatalı arada bırak; doyduğunu hissetmek yirmi dakika sürer."], ["Eat slowly", "Chew well and set the fork down; feeling full takes twenty minutes."]),
    Y(1, ["Bugün bir iyilik", "Bir selam, bir yardım, küçük bir sadaka; iyilik edenin önce kendi kalbi rahatlar."], ["One good deed today", "A greeting, a helping hand, a small charity; the giver's heart is eased first."]),
  ],
  ara: [
    Y(1, ["Kalk, beş dakika yürü", "Uzun oturmak dolaşımı yavaşlatır. Kalk, koridorda ya da dışarıda beş dakika yürü."], ["Stand up, walk five minutes", "Long sitting slows circulation. Get up and walk for five minutes."]),
    Y(1, ["Gözlerini dinlendir", "20 saniye boyunca 6 metre uzağa bak; göz yorgunluğu ve baş ağrısı azalır."], ["Rest your eyes", "Look 6 metres away for 20 seconds; less eye strain and fewer headaches."]),
    Y(0, ["Bir bardak su", "Hafif susuzluk bile dikkati düşürür; bir bardak su iç, omuzlarını gevşet."], ["A glass of water", "Even mild dehydration dulls focus; drink a glass and loosen your shoulders."]),
    Y(1, ["Duruşunu düzelt", "Sırtını yasla, ekranı göz hizasına al, ayaklar yere bassın. Bel ve boyun ağrısını önler."], ["Fix your posture", "Back against the chair, screen at eye level, feet flat."]),
  ],
  ikindi: [
    Y(1, ["Birkaç dakika zikir", "Namazın ardından birkaç dakika tesbih ya da sessizce zikir; zihin yavaşlar, kalp sükûnet bulur."], ["A few minutes of dhikr", "After the prayer, a few minutes of tasbih or quiet remembrance; the mind slows, the heart settles."]),
    Y(1, ["Bir dakika nefes", "Dört sayıda al, dört tut, altı sayıda ver; beş kez. Uzun nefes vermek sakinleştirir."], ["One minute of breathing", "In for four, hold four, out for six; five times. Long exhales calm you."]),
    Y(1, ["Gün ışığında yürü", "Hava açıksa on dakika dışarıda yürü; gün ışığı ve hareket ruh hâlini iyileştirir."], ["Walk in daylight", "If it's bright, walk outside for ten minutes; daylight and movement lift your mood."]),
    Y(1, ["Yarım saat sessizlik", "Bildirimleri yarım saat kapat, tek işe odaklan. Sürekli bölünmek zihni yorar."], ["Half an hour of quiet", "Mute notifications for half an hour and focus on one task."]),
  ],
  aksam: [
    Y(1, ["Bir yakınını ara", "Bir dostunu, anneni babanı ya da bir büyüğünü ara, hâlini sor. Gönül almak huzurun yarısıdır."], ["Call someone close", "Call a friend, a parent or an elder and ask how they are."]),
    Y(1, ["Sofrada telefon yok", "Akşam yemeğinde telefonu kaldır, ailenle konuş. Birlikte geçen vakit en sağlam bağdır."], ["No phone at the table", "Put the phone away at dinner and talk with your family."]),
    Y(1, ["Akşam yürüyüşü", "Yemekten sonra on dakika yürü; sindirime ve uykuya iyi gelir."], ["Evening walk", "Walk ten minutes after dinner; it helps digestion and sleep."]),
    Y(1, ["Günün üç güzel şeyi", "Bugün iyi giden üç şeyi düşün ve şükret. Şükür, sahip olduklarını görmeyi öğretir."], ["Three good things", "Think of three things that went well today and give thanks."]),
  ],
  yatsi: [
    Y(1, ["Günün muhasebesi", "Yatmadan önce günü gözden geçir: neyi iyi yaptın, kimin gönlünü kırdın? Yarın düzeltmeye niyet et, sonra bırak."], ["Review your day", "Before sleep, look back: what went well, whose heart did you hurt? Intend to mend it tomorrow, then let go."]),
    Y(1, ["Ekranı bırak", "Yatmadan bir saat önce telefonu başka odaya koy; ekran ışığı uykuyu geciktirir."], ["Put the screen away", "An hour before bed, leave the phone in another room; screen light delays sleep."]),
    Y(1, ["Erken yat", "Yedi-sekiz saat uyku; hem sabah namazına kalkmak hem gün boyu dinç olmak için en iyi yatırım."], ["Go to bed early", "Seven to eight hours of sleep: the best investment for rising for the dawn prayer and staying fresh."]),
    Y(1, ["Yarını hafiflet", "Yarın için üç kısa not al, sonra bırak. Yapılacaklar kâğıtta durunca zihin dinlenir."], ["Lighten tomorrow", "Jot three notes for tomorrow, then let go."]),
  ],
  cuma: [
    Y(1, ["Bugün Cuma", "Gusül al, temiz giyin; Cuma namazına gidiyorsan erken çık, hutbeyi dikkatle dinle. Bugün duayı ve salavatı çoğalt."], ["It's Friday", "Take a full bath and dress cleanly; if you go to the Friday prayer, leave early and listen closely to the sermon. Increase your du'a and blessings today."]),
  ],
};
// Yılın ritmi: Diyanet İşleri Başkanlığı dinî günler takvimi (2027). Kandiller o günün akşamı (gece) başlar.
// Kaynak: Diyanet 2027 dinî günler takvimi (basında yayımlanan liste, 14 Aralık 2026'da iki kaynaktan karşılaştırıldı).
// Yeni yılın takvimi yayımlanınca buraya eklenir. tur: kandil | ramazan (ilk oruç günü) | rbayram | kbayram (1. gün) | asure | hicri | ucay
export const DINI = {
  "2027-01-04": ["kandil", "Miraç Kandili", "Miraj Night"],
  "2027-01-22": ["kandil", "Berat Kandili", "Night of Bara'ah"],
  "2027-02-08": ["ramazan"],
  "2027-03-05": ["kandil", "Kadir Gecesi", "Laylat al-Qadr"],
  "2027-03-09": ["rbayram"],
  "2027-05-16": ["kbayram"],
  "2027-06-06": ["hicri"],
  "2027-06-15": ["asure"],
  "2027-08-13": ["kandil", "Mevlid Kandili", "Mawlid Night"],
  "2027-11-29": ["ucay"],
  "2027-12-02": ["kandil", "Regaib Kandili", "Raghaib Night"],
  "2027-12-24": ["kandil", "Miraç Kandili", "Miraj Night"],
};
const KANDIL_TR = {
  "Miraç Kandili": "Namazın farz kılındığı Miraç'ın yıldönümü. Bu gece namazını huşuyla kıl, birkaç rekât nafile ya da kaza ekle, dua et.",
  "Berat Kandili": "Af ve arınma gecesi olarak bilinir. Tövbe et, dua et; küs olduğun biri varsa barışmaya niyet et.",
  "Kadir Gecesi": "Kur'an'ın indirilmeye başlandığı gece. Uyumadan önce namaz, Kur'an, dua ve tövbe için bir vakit ayır.",
  "Mevlid Kandili": "Peygamber Efendimizin (s.a.v.) dünyaya teşrifinin yıldönümü. Siyerinden bir sayfa oku, salavat getir, bir iyilik yap.",
  "Regaib Kandili": "Üç ayların ilk kandili. Dua, namaz ve Kur'an için bir vakit ayır; Ramazan'a hazırlık başlasın.",
};
const KANDIL_EN = {
  "Miraj Night": "The anniversary of the Ascension, when the daily prayers were prescribed. Pray with presence tonight, add a few voluntary units, and make du'a.",
  "Night of Bara'ah": "Known as a night of forgiveness and renewal. Repent, pray, and resolve to make peace with anyone you are estranged from.",
  "Laylat al-Qadr": "The night the Qur'an began to be revealed. Before sleeping, set aside time for prayer, Qur'an, du'a and repentance.",
  "Mawlid Night": "The anniversary of the Prophet's birth. Read a page of his life, send blessings upon him, and do one good deed.",
  "Raghaib Night": "The first blessed night of the three holy months. Set aside time for du'a, prayer and Qur'an; begin preparing for Ramadan.",
};
const OZEL = {
  ucay: [["Üç aylar başladı", "Recep, Şaban, Ramazan. Bu üç ay boyunca her gün biraz Kur'an, biraz dua ve bir iyilik; Ramazan'a hazır gir."], ["The three holy months begin", "Rajab, Sha'ban, Ramadan. A little Qur'an, a little du'a and one good deed each day; arrive ready for Ramadan."]],
  hicri: [["Hicri yılbaşı", "Yeni yıla bir niyetle başla: geçen yılın muhasebesini yap, bu yıl edinmek istediğin bir güzel alışkanlığı seç."], ["Islamic New Year", "Begin the year with an intention: review the last one and choose one good habit to build this year."]],
  asure: [["Bugün Aşure günü", "Dilersen nafile oruç tut (sağlığın elveriyorsa); aşure pişirip komşularınla, yakınlarınla paylaş. Paylaşılan sofra bereketlidir."], ["Today is Ashura", "Fast voluntarily if you wish; cook ashure and share it with neighbours and family."]],
  rbayram: [["Bayramın mübarek olsun", "Bayram namazına git, anne babanı ve büyüklerini ziyaret et, çocukları sevindir; küs olduğunla barış."], ["Blessed Eid", "Attend the Eid prayer, visit your parents and elders, make the children happy, and make peace with anyone estranged."]],
  kbayram: [["Bayramın mübarek olsun", "Bayram namazına git, kurbanını paylaş, büyüklerini ziyaret et; komşunu ve ihtiyaç sahibini unutma."], ["Blessed Eid al-Adha", "Attend the Eid prayer, share your sacrifice, visit your elders; remember your neighbours and those in need."]],
  ramazanArife: [["Bu gece ilk teravih", "Yarın Ramazan başlıyor. Teravih kıl, sahura kalkmak için alarmını kur ve niyetini et. Sağlık sorunun varsa oruç için hekimine danış. Hayırlı Ramazanlar."], ["First tarawih tonight", "Ramadan begins tomorrow. Pray tarawih, set an alarm for suhoor and make your intention. If you have a health condition, ask your doctor about fasting."]],
  rbayramArife: [["Yarın Ramazan Bayramı", "Fitreni vermediysen bayram namazından önce ver; ihtiyaç sahibine erken ulaşsın. Bayram namazı için erken yat, yarın büyüklerini ziyaret et."], ["Eid tomorrow", "If you haven't given zakat al-fitr, give it before the Eid prayer so it reaches those in need in time. Sleep early for the Eid prayer; visit your elders tomorrow."]],
  kbayramArife: [["Yarın Kurban Bayramı", "Bayram namazı için erken yat. Kurban payını, ziyaret edeceğin büyüklerini ve ihtiyaç sahiplerini bugünden planla."], ["Eid al-Adha tomorrow", "Sleep early for the Eid prayer. Plan your sacrifice share, your visits and those in need today."]],
  oruc1: [["Yarın Pazartesi: nafile oruç", "Dilersen yarın nafile oruç tut; sahur için erken yat, alarmını kur. Kronik hastalığın varsa, ilaç kullanıyorsan ya da hamileysen önce hekimine danış."], ["Tomorrow is Monday: voluntary fast", "Fast tomorrow if you wish; sleep early and set an alarm for suhoor. If you have a chronic illness, take medication or are pregnant, ask your doctor first."]],
  oruc4: [["Yarın Perşembe: nafile oruç", "Dilersen yarın nafile oruç tut; sahur için erken yat, alarmını kur. Kronik hastalığın varsa, ilaç kullanıyorsan ya da hamileysen önce hekimine danış."], ["Tomorrow is Thursday: voluntary fast", "Fast tomorrow if you wish; sleep early and set an alarm for suhoor. If you have a chronic illness, take medication or are pregnant, ask your doctor first."]],
};
// Millî günler (her yıl aynı tarih). saat: bildirimin sabit saati (10 Kasım 09.05 saygı duruşundan önce).
// Atatürk'e söz yakıştırılmaz, İstiklal Marşı bestesi kullanılmaz; metinler yalnız anma ve yapılacak bir şey.
const MILLI = {
  "03-12": [["İstiklal Marşı'nın kabulü", "1921'de bugün kabul edildi; Mehmet Akif Ersoy'u rahmetle an. Bugün on kıtanın tamamını bir kez baştan sona oku."], ["Adoption of the National Anthem", "Adopted on this day in 1921; remember its poet Mehmet Akif Ersoy. Read all ten stanzas once today."]],
  "03-18": [["Çanakkale Zaferi ve Şehitleri Anma Günü", "Şehitlerimizi rahmetle an, onlar için bir Fatiha oku. Bugün bir büyüğüne Çanakkale'yi sor, dinle."], ["Çanakkale Victory and Martyrs' Day", "Remember the martyrs with mercy and recite al-Fatiha for them. Ask an elder about Çanakkale today and listen."]],
  "04-23": [["23 Nisan", "Ulusal Egemenlik ve Çocuk Bayramı kutlu olsun. Bugün bir çocuğu sevindir; birlikte oyna, bir kitap oku."], ["April 23", "Happy National Sovereignty and Children's Day. Make a child happy today: play together, read a book."]],
  "05-19": [["19 Mayıs", "Atatürk'ü Anma, Gençlik ve Spor Bayramı kutlu olsun. Bugün 30 dakika yürü ya da koş; bayramı hareketle kutla."], ["May 19", "Happy Commemoration of Atatürk, Youth and Sports Day. Walk or run for 30 minutes today."]],
  "07-15": [["15 Temmuz", "Demokrasi ve Millî Birlik Günü. Şehitlerimizi rahmetle, gazilerimizi minnetle an."], ["July 15", "Democracy and National Unity Day. Remember the martyrs with mercy and the veterans with gratitude."]],
  "08-30": [["30 Ağustos", "Zafer Bayramı kutlu olsun. Bu toprakları bize bırakanları rahmetle an; bugün bir gaziye ya da büyüğüne selam ver."], ["August 30", "Happy Victory Day. Remember those who left us this land; greet a veteran or an elder today."]],
  "10-29": [["29 Ekim", "Cumhuriyet Bayramı kutlu olsun. Bayrağını as, ailenle bayramı kutla."], ["October 29", "Happy Republic Day. Hang your flag and celebrate with your family."]],
  "11-10": [["10 Kasım", "Saat 09.05'te bir dakikalık saygı duruşu. Atatürk'ü ve aziz şehitlerimizi rahmetle anıyoruz."], ["November 10", "One minute of silence at 09:05. We remember Atatürk and our martyrs with mercy."], [9, 0]],
};
// Cumartesi çarşı günü: kazancın ve harcamanın helal, ölçülü, bilinçli olması. Çarşı bölümü marka damgalamaz;
// burada da hiçbir marka övülmez ya da yerilmez, yalnız bilmeye ve ölçüye çağrılır. Dokununca Çarşı açılır.
const CARSI = [
  [["Alışverişte ölçü", "Listeyle çık, ihtiyacın kadar al; indirim diye fazlasını sepete koyma. İsraf hem cebi hem bereketi götürür."], ["Shop with measure", "Go with a list and buy what you need; don't overfill the basket for a discount. Waste drains both pocket and blessing."]],
  [["Emeği tanı", "Aldığın ürünü kimin, nerede ürettiğini merak et. Çarşı'da adını ara ya da barkodunu okut, künyesine bak; bilerek seç."], ["Know the maker", "Wonder who made what you buy, and where. Search it in Çarşı or scan its barcode and read its record; choose knowingly."]],
  [["Mahallenin esnafı", "Bu hafta bir alışverişini mahallendeki esnaftan yap, selamını ver. Komşunun dükkânı açık kaldıkça mahalle yaşar."], ["Your local shopkeeper", "Make one purchase this week from a shop in your neighbourhood and greet them. A street lives while its shops stay open."]],
  [["Kul hakkı", "Borcun varsa vaktinde öde, aldığın fişi kontrol et, emanetini sahibine ver. Helal kazanç ve hak gözetmek huzurun temelidir."], ["Others' rights", "Pay debts on time, check your receipts, return what was entrusted to you. Honest earning and respecting rights are the root of peace."]],
];
const anahtar = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const gunEkle = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const dini = (d) => DINI[anahtar(d)] || null;
// Oruç tutulmayan günler: Ramazan Bayramı 1. gün, Kurban Bayramı 1–4. gün
function bayramGunu(d) {
  for (let k = 0; k < 4; k++) { const x = dini(gunEkle(d, -k)); if (x && ((x[0] === "rbayram" && k === 0) || x[0] === "kbayram")) return true; }
  return false;
}
/** Günün özel durakları: { durak: {title, body} } — o günün aynı adlı durağının yerine geçer. */
export function ozelDuraklar(gun, { dil = "tr", ramazan = false, yarinRamazan = false, oruc = true } = {}) {
  const en = dil === "en", sec = (k) => { const [tr, e] = OZEL[k]; const [title, body] = en ? e : tr; return { title, body }; };
  const out = {}, bugun = dini(gun), yarin = dini(gunEkle(gun, 1));
  const milli = MILLI[anahtar(gun).slice(5)];
  if (milli) { const [title, body] = en ? milli[1] : milli[0]; out.sabah = { title, body, ...(milli[2] ? { saat: milli[2] } : {}) }; }
  if (bugun) {
    const [tur, adTr, adEn] = bugun;
    if (tur === "kandil") out.aksam = en ? { title: `Tonight: ${adEn}`, body: KANDIL_EN[adEn] } : { title: `Bu gece ${adTr}`, body: KANDIL_TR[adTr] };
    else if (OZEL[tur] && !out.sabah) out.sabah = sec(tur);
  }
  if (yarin) {
    if (yarin[0] === "ramazan") out.aksam = sec("ramazanArife");
    else if (yarin[0] === "rbayram") out.yatsi = sec("rbayramArife");
    else if (yarin[0] === "kbayram") out.yatsi = sec("kbayramArife");
  }
  if (gun.getDay() === 6 && !out.ogle) {
    const c = CARSI[Math.floor(gunNo(gun) / 7) % CARSI.length], [title, body] = en ? c[1] : c[0];
    out.ogle = { title, body, git: "#/carsi" };
  }
  const g = gunEkle(gun, 1).getDay();
  if (oruc && !out.yatsi && (g === 1 || g === 4) && !ramazan && !yarinRamazan && !(yarin && yarin[0] === "ramazan") && !bayramGunu(gunEkle(gun, 1))) out.yatsi = sec(g === 1 ? "oruc1" : "oruc4");
  return out;
}
// Sıklık: kaç durak. 0 kapalı · 4 sade · 6 dengeli (varsayılan) · 8 tam
const DURAK = { 4: ["sabah", "ogle", "aksam", "yatsi"], 6: ["sabah", "ayet", "ogle", "ikindi", "aksam", "yatsi"], 8: ["sabah", "ayet", "ara1", "ogle", "ara2", "ikindi", "aksam", "yatsi"] };
const ekle = (d, m) => new Date(+d + m * 60000);
const kenar = (d, h, m, yon) => { const x = new Date(d); x.setHours(h, m, 0, 0); return yon < 0 ? (d < x ? x : d) : (d > x ? x : d); };

/**
 * Bir günün yol durakları: [{at, durak, title, body}] — t: o günün vakitleri (V.times); "ayet" durağının metni
 * app.js'te meal verisinden doldurulur. Vakte ±20 dk denk gelirse 25 dk kayar.
 */
export function yolPlani(gun, t, { adet = 6, dil = "tr", ramazan = false, yarinRamazan = false, oruc = true } = {}) {
  const ozel = ozelDuraklar(gun, { dil, ramazan, yarinRamazan, oruc });
  const duraklar = DURAK[adet] || DURAK[6], n = gunNo(gun), out = [], vakitler = Object.values(t).filter((x) => x instanceof Date);
  const zamanlar = {
    sabah: kenar(ekle(t.gunes, 30), 7, 30, -1),
    ayet: kenar(ekle(t.gunes, 150), 9, 30, -1),
    ara1: ekle(t.ogle, -75),
    ogle: ekle(t.ogle, 40),
    ara2: new Date((+t.ogle + +t.ikindi) / 2 + 20 * 60000),
    ikindi: ekle(t.ikindi, 25),
    aksam: ekle(t.aksam, 50),
    yatsi: kenar(ekle(t.yatsi, 40), 23, 0, 1),
  };
  const cuma = gun.getDay() === 5;
  duraklar.forEach((d, i) => {
    if (cuma && d === "ara1") return;                          // Cuma: öğleden önceki yer hazırlık hatırlatmasının
    let at = zamanlar[d];
    for (let k = 0; k < 3 && vakitler.some((v) => Math.abs(v - at) < 20 * 60000); k++) at = ekle(at, 25);
    if (ozel[d]) {
      const { saat, ...o } = ozel[d];
      if (saat) { at = new Date(gun); at.setHours(saat[0], saat[1], 0, 0); }
      out.push({ at, durak: d, ozel: true, ...o }); return;
    }
    if (d === "ayet") { out.push({ at, durak: d }); return; }
    let havuz = (d === "ogle" && cuma) ? YOL.cuma : YOL[d.startsWith("ara") ? "ara" : d];
    if (cuma && d === "ogle") at = ekle(t.ogle, -75);        // Cuma: namazdan önce hazırlık
    if (ramazan) havuz = havuz.filter((m) => m.r);
    if (!havuz.length) return;
    const m = havuz[(n + i) % havuz.length];
    const [title, body] = m[dil] || m.tr;
    out.push({ at, durak: d, title, body });
  });
  return out.sort((a, b) => a.at - b.at);
}
