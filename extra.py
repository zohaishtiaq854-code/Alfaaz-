import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args
JS=r"""(SC)=>{
 const mk=h=>SC.vocab.map(([ph,me])=>({ph,me,hist:h[ph]||[]}));
 const items=[];const mean=ph=>SC.vocab.find(v=>v[0]==ph)[1];
 SC.vocab.forEach(([ph,me])=>items.push({u:ph,exp:me}));
 Object.entries(SC.variants).forEach(([ph,vs])=>vs.forEach(u=>items.push({u,exp:mean(ph)})));
 SC.partial.forEach(([u,ph])=>items.push({u,exp:mean(ph)}));
 SC.unseen.forEach(u=>items.push({u,exp:null}));
 const DEFV=DEF.map(d=>({ph:d[0],me:d[1]}));
 function ip(u,pool,acc,ask,mar){const n=norm(u);const r=[...DEFV,...pool].map(e=>({e,s:sim(n,norm(e.ph))})).sort((x,y)=>y.s-x.s);
   if(r[0].s>=acc&&(!r[1]||r[0].s-r[1].s>=mar))return{k:'ok',e:r[0].e};const c=r.filter(x=>x.s>=ask).slice(0,3);return c.length?{k:'ask',c:c.map(x=>x.e)}:{k:'unk'}}
 const V=mk({});const sweep=[];
 for(const mar of [0,.1]) for(const acc of [.55,.6,.65,.7,.75,.85]){let wrong=0,und=0,ex=[];
   items.forEach(it=>{const r=ip(it.u,V,acc,.45,mar);if(r.k=='ok'){if(r.e.me==it.exp)und++;else{wrong++;ex.push(it.u+'→'+r.e.me)}}});
   sweep.push({mar,acc,understood:und,wrong,ex:ex.slice(0,4).join('; ')});}
 // time-of-day: patient usually asks for tea in the evening
 const H={'chai chai':['e','e','e','e'],'cold cold':['n','n','n']};
 const Vt=mk(H);const tests=[['chai','e'],['chai','m'],['cold','n'],['cold','a']];
 const time=tests.map(([u,tb])=>{S.tb=tb;const r=interp(u,'P',Vt);return {u,tb,k:r.k,got:r.e?r.e.me:(r.c||[]).map(e=>e.me).join(' | ')}});
 return {sweep,time};}"""
async def main():
    sc=json.load(open(HERE/'scenarios.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        pg=await b.new_page();await pg.goto(APP);await pg.wait_for_timeout(600)
        r=await pg.evaluate(JS,sc);await b.close()
    for s in r['sweep']:print(s)
    for t in r['time']:print(t)
    json.dump(r,open(HERE/'extra.json','w'),indent=1)
asyncio.run(main())
