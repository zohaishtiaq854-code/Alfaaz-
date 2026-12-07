import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args
JS = r"""
(SC)=>{
 const V = SC.vocab.map(([ph,me])=>({ph,me,hist:[]}));
 const mean = ph => SC.vocab.find(v=>v[0]==ph)[1];
 const items=[];
 SC.vocab.forEach(([ph,me])=>items.push({cat:'Exact',u:ph,exp:me}));
 Object.entries(SC.variants).forEach(([ph,vs])=>vs.forEach(u=>items.push({cat:'Variant',u,exp:mean(ph)})));
 SC.partial.forEach(([u,ph])=>items.push({cat:'Partial',u,exp:mean(ph)}));
 SC.unseen.forEach(u=>items.push({cat:'Unseen',u,exp:null}));
 SC.defaults.forEach(([u,me])=>items.push({cat:'Default',u,exp:me}));
 S.tb='a';
 const pool=[...DEF.map(d=>({ph:d[0],me:d[1]})),...V];
 const out=[];
 items.forEach(it=>{const n=norm(it.u);
   // A: personal vocabulary, exact match only
   const ex=pool.find(e=>norm(e.ph)==n);
   const a= ex? (ex.me==it.exp?'understood':'wrong') : (it.exp?'not_understood':'correct_reject');
   // B: personal vocabulary + fuzzy, no clarification (accept rule of interp() only)
   const r=pool.map(e=>({e,s:sim(n,norm(e.ph))})).sort((x,y)=>y.s-x.s);
   let b; if(r[0].s>=.85&&(!r[1]||r[0].s-r[1].s>=.1)) b= r[0].e.me==it.exp?'understood':'wrong';
   else b= it.exp?'not_understood':'correct_reject';
   // C: full app
   const c=interp(it.u,'P',V); let cc;
   if(c.k=='ok') cc=c.e.me==it.exp?'understood':'wrong';
   else if(c.k=='ask') cc= it.exp&&c.c.some(e=>e.me==it.exp)?'clarified':(it.exp?'not_understood':'unnecessary_question');
   else cc= it.exp?'not_understood':'correct_reject';
   out.push({cat:it.cat,u:it.u,A:a,B:b,C:cc});});
 return out;
}"""
async def main():
    sc=json.load(open(HERE/'scenarios.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        pg=await b.new_page(); await pg.goto(APP); await pg.wait_for_timeout(600)
        r=await pg.evaluate(JS,sc); await b.close()
    json.dump(r,open(HERE/'ablation.json','w'),indent=1)
    from collections import Counter
    for k in 'ABC':
        print(k,'ALL',Counter(x[k] for x in r))
        for cat in ['Exact','Variant','Partial','Default','Unseen']:
            print('  ',cat,dict(Counter(x[k] for x in r if x['cat']==cat)))
asyncio.run(main())
