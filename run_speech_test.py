"""Run real Web Speech transcripts (from speech-test.html) through Alfaaz's own interp().
Usage: python run_speech_test.py alfaaz_speech_test.json  -> speech_test_results.json + summary"""
import asyncio, json, sys
from collections import Counter
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args
JS = r"""
(D)=>{const V=D.vocab.map(([ph,me])=>({ph,me,hist:[]}));S.tb='a';
 return D.items.map(x=>{const t=(x.alts&&x.alts.length)?x.alts[0].t:'';let o,got=null;
  if(!t){o='no_transcript'}else{const c=interp(t,'P',V);
   if(c.k=='ok'){got=c.e.me;o=c.e.me==x.meaning?'understood':'wrong'}
   else if(c.k=='ask'){const m=c.c.map(e=>e.me);got=m.join(' / ');o=m.includes(x.meaning)?'clarified':'not_understood'}
   else o='not_understood'}
  // exact-match baseline with the same vocabulary
  const ex=t&&V.find(e=>norm(e.ph)==norm(t));
  return {...x,transcript:t,outcome:o,proposed:got,exact_vocab:ex?(ex.me==x.meaning?'understood':'wrong'):'not_understood'}})}"""
async def main(path):
    D=json.load(open(path)); D['vocab']=json.load(open(HERE/'scenarios.json'))['vocab']
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args()); pg=await b.new_page(); await pg.goto(APP); await pg.wait_for_timeout(600)
        r=await pg.evaluate(JS,D); await b.close()
    json.dump(r,open(HERE/'speech_test_results.json','w'),indent=1,ensure_ascii=False)
    for st in ['normal','slow','soft',None]:
        rows=[x for x in r if st is None or x['style']==st]
        print(st or 'ALL', len(rows), dict(Counter(x['outcome'] for x in rows)), 'exact-vocab:',dict(Counter(x['exact_vocab'] for x in rows)))
    for x in r: print(f"{x['style']:6} {x['phrase']:14} -> {x['transcript']!r:28} {x['outcome']}")
asyncio.run(main(sys.argv[1]))
