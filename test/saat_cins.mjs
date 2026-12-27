// Saat Vitrini: ürün adına göre doğru türde mi, doğru 3B görseli mi alıyor? (node test/saat_cins.mjs [canlı vitrin.json → türlerin sayısı])
import { existsSync, readFileSync } from 'node:fs';
const kaynak = readFileSync(new URL('../saat-vitrini/www/js/app.js', import.meta.url), 'utf8');
const al = (ad) => { const i = kaynak.indexOf(`  const ${ad} = (`); if (i < 0) throw new Error(ad + ' yok'); return kaynak.slice(i, kaynak.indexOf(';\n', i) + 2); };
const cinsB = kaynak.indexOf('  const cins = ('), cinsS = kaynak.indexOf('  function simge(', cinsB);
const { cins, gorsel } = new Function(al('katla') + al('tur') + kaynak.slice(cinsB, cinsS) + 'return { cins, gorsel };')();
const D = [
  ['saat', 'Çelik Kordonlu Erkek Kol Saati', 'saat'], ['saat', 'NC34-29B637-DCL2-SET Erkek Kol Saati', 'saat'], ['saat', 'Taşlı Kadran Gümüş Çelik Kadın Kol Saati', 'saat'], ['saat', 'Model 5082', 'saat'],
  ['saat', 'Altın Detaylı Çelik Halat Bileklik', 'bileklik'], ['saat', 'Çelik Zarafet Bilekliği', 'bileklik'], ['saat', 'Altın Bileziği', 'bileklik'], ['saat', '925 Ayar Gümüş Kaplan Gözü Taşlı Erkek Bileklik', 'bileklik'], ['saat', 'Bej Tişört', 'aksesuar'], ['saat', 'Dışı Kahverengi, İçi Turuncu Cüzdan', 'aksesuar'],
  ['saat', 'NC89-K3048 Masa Saati', 'masa'], ['saat', 'NC99-2235-ALU5 Duvar Saati', 'masa'], ['saat', '50 mm Cep Saati', 'cep'], ['saat', 'Limited Kurmalı CEP SAATİ', 'cep'], ['saat', 'Polarize Güneş Gözlüğü 58 mm', 'gozluk'],
  ['akilli', 'Pembe Akıllı Saat (41 mm)', 'akilli'], ['aksesuar', 'Mavi ÇAKMAK GAZI', 'aksesuar'], ['aksesuar', 'Taş Çakmak Taşı', 'aksesuar'], ['aksesuar', '020171 Çakmak', 'cakmak'], ['aksesuar', 'Howling Wolf', 'cakmak', 'Zippo'],
  ['aksesuar', 'Kesme Oltu Taşlı Tespih', 'tespih'], ['aksesuar', 'Gümüş Tesbih 113', 'tespih'], ['aksesuar', 'Serçe Parmak Erkek Yüzük', 'yuzuk'], ['aksesuar', 'Tuğralı Kol Düğmesi 22', 'dugme'], ['aksesuar', '262205 Kalem', 'kalem'], ['aksesuar', 'Puro Kılıfı', 'aksesuar'],
  ['kulup', 'Doğaltaş Bileklik HBG2401', 'bileklik'], ['kulup', 'GS Kol Saati RB-44.4', 'saat'], ['kulup', 'Doğal Taş Çelik Tespih', 'tespih'],
];
// [tur, ad, beklenen görsel ('' = simge kalır), özellik]
const G = [
  ['saat', 'Çelik Kordonlu Kol Saati', 'saat-celik'], ['saat', 'Hakiki Deri Erkek Kol Saati', 'saat-deri'], ['saat', 'Siyah Hakiki Deri Erkek Kol Saati', 'saat-klasik'], ['saat', 'Hasır Kordonlu Kol Saati', 'saat-hasir'], ['saat', 'Klasik Kol Saati', 'saat-klasik'],
  ['saat', 'Spor Kol Saati', 'saat-spor'], ['saat', 'Takvimli Kol Saati', 'saat-takvim'], ['saat', 'X100 Erkek Kol Saati', 'saat-deri', ['Deri kordon']], ['saat', 'Sarı Kadın Kol Saati', 'saat-takvim'], ['akilli', 'Fenix Akıllı Saat', 'akilli'],
  ['aksesuar', 'Pırlanta Erkek Yüzük', 'yuzuk-tasli'], ['aksesuar', 'Gümüş Yüzük', 'yuzuk'], ['kulup', 'Deri Bileklik', 'bileklik-deri'], ['aksesuar', 'Pırlanta Gümüş Bileklik', 'bileklik-gumus'], ['aksesuar', 'Çelik Künye', 'kunye'], ['kulup', 'Doğal Taş Bileklik', ''], ['kulup', 'Silikon Bileklik', ''],
  ['saat', 'Çelik Örgü Bileklik', 'bileklik-gumus'], ['aksesuar', 'Puro Kılıfı', 'kilif'], ['aksesuar', 'Oltu Taşlı Tespih', 'tespih'], ['aksesuar', 'Hediyelik', 'hediye'], ['kulup', 'Atkı', ''], ['saat', 'Güneş Gözlüğü', 'gozluk'], ['saat', 'Masa Saati', 'masa-saati'], ['saat', 'Cep Saati', 'cep-saati'], ['aksesuar', 'Kol Düğmesi', 'kol-dugmesi'], ['aksesuar', '262205 Kalem', 'kalem'], ['aksesuar', '020171 Çakmak', 'cakmak'],
];
let hata = 0;
for (const [tur, ad, b, ozellik] of G) { const s = gorsel({ id: ad, tur, ad, marka: 'X', ozellik }); if (s !== b || (s && !existsSync(new URL(`../saat-vitrini/www/urunler/${s}.webp`, import.meta.url)))) { hata++; console.log('✘ görsel', ad, '→', s, 'beklenen', b); } }
for (const [tur, ad, b, marka = 'X'] of D) { const s = cins({ tur, ad, marka }); if (s !== b) { hata++; console.log('✘', ad, '→', s, 'beklenen', b); } }
if (process.argv[2]) { const say = {}; for (const u of JSON.parse(readFileSync(process.argv[2])).items) { const k = `${u.tur || 'saat'}→${cins(u)}→${gorsel(u) || 'simge'}`; (say[k] ||= []).push(u.ad); } for (const [k, v] of Object.entries(say)) console.log(k, v.length, v.length < 30 ? v.slice(0, 2) : ''); }
console.log('SONUÇ', hata ? `KALDI (${hata})` : `GEÇTİ (${D.length} ad, ${G.length} görsel)`); process.exit(hata ? 1 : 0);
