import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args
JS = r"""
(SC)=>{
 const V = SC.vocab.map(([ph,me])=>({ph,me,hist:[]}));
 const mean = ph => SC.vocab.find(v=>v[0]==ph)[1];
 const items=[];
 SC.vocab.forEach(([ph,me])=>items.push({cat:'Exact personal phrase',u:ph,exp:me}));
 Object.entries(SC.variants).forEach(([ph,vs])=>vs.forEach(u=>items.push({cat:'Recognition-error variant',u,exp:mean(ph)})));
 SC.partial.forEach(([u,ph])=>items.push({cat:'Partial utterance',u,exp:mean(ph)}));
 SC.unseen.forEach(u=>items.push({cat:'Unseen phrase',u,exp:null}));
 SC.defaults.forEach(([u,me])=>items.push({cat:'Default command',u,exp:me}));
 S.tb='a';  // fixed part of day; no usage history, so the time bonus is 0
 // parameterised copy of interp() used for the threshold analysis; checked against interp() below
 const DEFV = DEF.map(d=>({ph:d[0],me:d[1],hist:[]}));
 function ip(u,mode,pool,acc,ask,mar){const n=norm(u);
   if(mode=='B'){const d=DEF.find(x=>x[0]==n);return d?{k:'ok',e:{me:d[1]}}:{k:'unk'}}
   const r=[...DEFV,...pool].map(e=>({e,s:sim(n,norm(e.ph))})).sort((x,y)=>y.s-x.s);
   if(r[0]&&r[0].s>=acc&&(!r[1]||r[0].s-r[1].s>=mar))return{k:'ok',e:r[0].e};
   const c=r.filter(x=>x.s>=ask).slice(0,3);return c.length?{k:'ask',c:c.map(x=>x.e)}:{k:'unk'}}
 function classify(it,res,pool,acc,ask,mar,mode){
   const exp=it.exp;
   if(res.k=='ok'){ if(exp&&res.e.me==exp) return {o:'understood',steps:2};
     // wrong proposal: patient presses "Not what I meant" -> retry without that entry
     if(mode=='B') return {o:'wrong_proposal_fail',steps:null};
     const r2=ip(it.u,'P',pool.filter(e=>e!==res.e),acc,ask,mar);
     const opts=(r2.c||[]).filter(e=>e!==res.e);
     if(exp&&opts.some(e=>e.me==exp)) return {o:'wrong_proposal_recovered',steps:3};
     return {o:exp?'wrong_proposal_fail':'wrong_proposal_unseen',steps:null}; }
   if(res.k=='ask'){ const uniq=new Set(res.c.map(e=>e.me)).size<res.c.length;
     if(exp&&res.c.some(e=>e.me==exp)) return {o:'clarified',steps:2,dup:uniq};
     return {o:exp?'not_understood':'unnecessary_question',steps:null,dup:uniq}; }
   return {o:exp?'not_understood':'correct_reject',steps:null};
 }
 const conds={'Baseline (exact default commands)':['B',[]],'Baseline (fuzzy, no personal vocabulary)':['P',[]],'Alfaaz personalized':['P',V]};
 const out=[];
 // sanity check: parameterised copy equals the app's interp()
 let mism=0; items.forEach(it=>{const a=interp(it.u,'P',V),b=ip(it.u,'P',V,.85,.45,.1);
   const ka=a.k+(a.e?a.e.me:'')+(a.c?a.c.map(e=>e.me).join('|'):''), kb=b.k+(b.e?b.e.me:'')+(b.c?b.c.map(e=>e.me).join('|'):''); if(ka!=kb)mism++});
 for(const [name,[mode,pool]] of Object.entries(conds)) items.forEach(it=>{
   const res = mode=='B'? interp(it.u,'B',[]) : interp(it.u,'P',pool);
   const c=classify(it,res,pool,.85,.45,.1,mode);
   out.push({cond:name,cat:it.cat,u:it.u,exp:it.exp,k:res.k,got:res.e?res.e.me:(res.c?res.c.map(e=>e.me).join(' | '):''),...c});});
 // threshold sweep (personalized)
 const sweep=[];
 for(const acc of [.75,.80,.85,.90,.95]) for(const ask of [.35,.45,.55]){
   const cnt={};items.forEach(it=>{const res=ip(it.u,'P',V,acc,ask,.1);const c=classify(it,res,V,acc,ask,.1,'P');cnt[c.o]=(cnt[c.o]||0)+1});
   sweep.push({acc,ask,...cnt});}
 return {mismatch:mism,n:items.length,rows:out,sweep};
}
"""
async def main():
    sc=json.load(open(HERE/'scenarios.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(APP); await pg.wait_for_timeout(600)
        r=await pg.evaluate(JS,sc); await b.close()
    json.dump(r,open(HERE/'results.json','w'),indent=1)
    print('scenarios',r['n'],'| interp mismatches',r['mismatch'],'| errors',errs)
asyncio.run(main())
