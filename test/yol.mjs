import assert from "node:assert/strict";
import { yolPlani, gununOgudu, ozelDuraklar, ramazanMi, DINI } from "../www/js/ogut.js";
import { times } from "../www/js/vakit.js";
import { kur, deneme } from "../www/js/bildirim.js";

const date = md => new Date("2027-" + md + "T12:00:00");
const ist = d => times(41.01, 28.97, d);
for (const md of ["02-07","03-09","03-10","03-11","05-16","05-17","05-18","05-19"]) {
  assert.doesNotMatch(ozelDuraklar(date(md)).yatsi?.title || "", /nafile/i, md);
}
assert.match(ozelDuraklar(date("01-03")).yatsi.title, /nafile/);
assert(!ozelDuraklar(date("01-03"), {oruc:false}).yatsi);
assert.equal(ozelDuraklar(date("01-02")).ogle.git, "#/carsi");
assert.equal(ozelDuraklar(date("05-19")).sabah.title, "19 Mayıs");
const anma = date("11-10"), t = ist(anma);
t.gunes = new Date("2027-11-10T09:00:00");
assert(yolPlani(anma,t)[0].at <= t.gunes - 1200000);
assert.equal(yolPlani(anma,t,{adet:0}).length,0);
assert.equal(yolPlani(anma,t).length,6);
const eski = DINI["2027-05-19"];
try {
  DINI["2027-05-19"] = ["hicri"];
  assert(ozelDuraklar(date("05-19")).ikindi);
  assert.match(yolPlani(date("05-19"),ist(date("05-19")),{adet:4})[0].body,/Hicri/);
} finally { if (eski) DINI["2027-05-19"]=eski; else delete DINI["2027-05-19"]; }
let ram=0;
for(let d=date("01-01"); d.getFullYear()===2027; d.setDate(d.getDate()+1)){
  const v = ist(d);
  if (ramazanMi(d)) {
    ram++;
    assert.match(gununOgudu(d).ogut,/hekim/);
  }
  for(const dil of ["tr","en"]) for(const adet of [4,6,8]){
    const plan=yolPlani(d,v,{adet,dil});
    assert(plan.length<=adet && plan.length>=adet-1);
    for(const m of plan){
      if(m.durak!=="ayet") assert(m.title && m.body, String(d));
      assert(Object.values(v).every(x=>Math.abs(x-m.at)>=1200000));
      if(ramazanMi(d) && m.at<v.aksam) assert.doesNotMatch(m.body||"",/su iç|öğle yemeği|drink water|lunch|kahvaltı/i);
    }
  }
}
assert.equal(ram,29);
const pending=new Map();
globalThis.window={Capacitor:{getPlatform:()=>"ios",Plugins:{LocalNotifications:{
  getPending:async()=>({notifications:[...pending.values()]}),
  cancel:async({notifications})=>notifications.forEach(n=>pending.delete(n.id)),
  schedule:async({notifications})=>notifications.forEach(n=>pending.set(n.id,n))
}}}};
await Promise.all([1,2,3,4,5,5,6].map(k=>kur(Array.from({length:40},(_,i)=>({id:k*1000+i,at:new Date()})),k*1000)));
assert.equal(pending.size,63);
await deneme();
assert.equal(pending.size,64);
console.log("2027 · 2190 plan, 29 Ramazan günü, çakışmalar ve iOS 64 geçti");
import { diniGunler, hicri } from "../www/js/vakit.js";
const takvim = diniGunler(date("01-01"),14);
assert.equal(takvim[0].anahtar,"2027-01-04");
for (const k of Object.keys(DINI)) assert(takvim.some(x=>x.anahtar===k && !x.tahmini));
assert.equal(hicri(date("03-08")).gun,29);
assert.equal(hicri(date("03-09")).ay,10);
