import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args
JS = r"""
(SC)=>{
 const mean=ph=>SC.vocab.find(v=>v[0]==ph)[1];
 const items=[];
 SC.vocab.forEach(([ph,me])=>items.push({u:ph,exp:me}));
 Object.entries(SC.variants).forEach(([ph,vs])=>vs.forEach(u=>items.push({u,exp:mean(ph)})));
 SC.partial.forEach(([u,ph])=>items.push({u,exp:mean(ph)}));
 SC.unseen.forEach(u=>items.push({u,exp:null}));
 SC.defaults.forEach(([u,me])=>items.push({u,exp:me}));
 const pool=[...DEF.map(d=>({ph:d[0],me:d[1]})),...SC.vocab.map(([ph,me])=>({ph,me}))];
 // bonus(e) = B * share of past uses in the current part of day; here share is 0 or 1 (worst/best case)
 function run(B,who){const cnt={understood:0,clarified:0,not_understood:0,wrong:0,unseen_ok:0,unseen_q:0};
  items.forEach(it=>{const n=norm(it.u);
   const r=pool.map(e=>{let s=sim(n,norm(e.ph));const target=(e.me==it.exp);
     if(who=='others'&&!target)s+=B; if(who=='target'&&target)s+=B; return{e,s}}).sort((x,y)=>y.s-x.s);
   let o;
   if(r[0].s>=.85&&(!r[1]||r[0].s-r[1].s>=.1)) o= r[0].e.me==it.exp?'understood':'wrong';
   else{const c=r.filter(x=>x.s>=.45).slice(0,3); if(c.length) o= it.exp&&c.some(x=>x.e.me==it.exp)?'clarified':(it.exp?'not_understood':'unseen_q'); else o= it.exp?'not_understood':'unseen_ok';}
   cnt[o]++;});return cnt;}
 const out=[];for(const B of [0,.025,.05,.075,.1,.15,.2]){out.push({B,worst:run(B,'others'),best:run(B,'target')})}
 return out;}
"""
async def main():
    sc=json.load(open(HERE/'scenarios.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        pg=await b.new_page(); await pg.goto(APP); await pg.wait_for_timeout(600)
        r=await pg.evaluate(JS,sc); await b.close()
    json.dump(r,open(HERE/'bonus_sweep.json','w'),indent=1)
    for x in r: print(x['B'],'WORST',x['worst'],'\n     BEST ',x['best'])
asyncio.run(main())
