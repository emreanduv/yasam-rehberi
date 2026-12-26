// Saat Vitrini: ürün çizimi adına göre doğru türde mi? (node test/saat_cins.mjs [canlı vitrin.json → türlerin sayısı])
import { readFileSync } from 'node:fs';
const kaynak = readFileSync(new URL('../saat-vitrini/www/js/app.js', import.meta.url), 'utf8');
const al = (ad) => { const i = kaynak.indexOf(`  const ${ad} = (`); if (i < 0) throw new Error(ad + ' yok'); return kaynak.slice(i, kaynak.indexOf(';\n', i) + 2); };
const cinsB = kaynak.indexOf('  const cins = ('), cinsS = kaynak.indexOf('  function simge(', cinsB);
const cins = new Function(al('katla') + al('tur') + kaynak.slice(cinsB, cinsS) + 'return cins;')();
const D = [
  ['saat', 'Çelik Kordonlu Erkek Kol Saati', 'saat'], ['saat', 'NC34-29B637-DCL2-SET Erkek Kol Saati', 'saat'], ['saat', 'Taşlı Kadran Gümüş Çelik Kadın Kol Saati', 'saat'], ['saat', 'Model 5082', 'saat'],
  ['saat', 'Altın Detaylı Çelik Halat Bileklik', 'bileklik'], ['saat', '925 Ayar Gümüş Kaplan Gözü Taşlı Erkek Bileklik', 'bileklik'], ['saat', 'Bej Tişört', 'aksesuar'], ['saat', 'Dışı Kahverengi, İçi Turuncu Cüzdan', 'aksesuar'],
  ['saat', 'NC89-K3048 Masa Saati', 'masa'], ['saat', 'NC99-2235-ALU5 Duvar Saati', 'masa'], ['saat', '50 mm Cep Saati', 'cep'], ['saat', 'Limited Kurmalı CEP SAATİ', 'cep'], ['saat', 'Polarize Güneş Gözlüğü 58 mm', 'gozluk'],
  ['akilli', 'Pembe Akıllı Saat (41 mm)', 'akilli'], ['aksesuar', 'Mavi ÇAKMAK GAZI', 'aksesuar'], ['aksesuar', 'Taş Çakmak Taşı', 'aksesuar'], ['aksesuar', '020171 Çakmak', 'cakmak'], ['aksesuar', 'Howling Wolf', 'cakmak', 'Zippo'],
  ['aksesuar', 'Kesme Oltu Taşlı Tespih', 'tespih'], ['aksesuar', 'Gümüş Tesbih 113', 'tespih'], ['aksesuar', 'Serçe Parmak Erkek Yüzük', 'yuzuk'], ['aksesuar', 'Tuğralı Kol Düğmesi 22', 'dugme'], ['aksesuar', '262205 Kalem', 'kalem'], ['aksesuar', 'Puro Kılıfı', 'aksesuar'],
  ['kulup', 'Doğaltaş Bileklik HBG2401', 'bileklik'], ['kulup', 'GS Kol Saati RB-44.4', 'saat'], ['kulup', 'Doğal Taş Çelik Tespih', 'tespih'],
];
let hata = 0;
for (const [tur, ad, b, marka = 'X'] of D) { const s = cins({ tur, ad, marka }); if (s !== b) { hata++; console.log('✘', ad, '→', s, 'beklenen', b); } }
if (process.argv[2]) { const say = {}; for (const u of JSON.parse(readFileSync(process.argv[2])).items) { const k = `${u.tur || 'saat'}→${cins(u)}`; (say[k] ||= []).push(u.ad); } for (const [k, v] of Object.entries(say)) console.log(k, v.length, v.length < 30 ? v.slice(0, 2) : ''); }
console.log('SONUÇ', hata ? `KALDI (${hata})` : `GEÇTİ (${D.length} ad)`); process.exit(hata ? 1 : 0);
