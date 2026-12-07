import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args

async def main():
    res=[]
    def rec(name,ok,detail): res.append({'test':name,'pass':bool(ok),'detail':detail}); print('PASS' if ok else 'FAIL',name,'|',detail)
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        async def fresh():
            ctx=await b.new_context(viewport={'width':430,'height':900}); pg=await ctx.new_page()
            await pg.add_init_script("window.__tts=[];")
            await pg.goto(APP); await pg.wait_for_timeout(600)
            # record speech output calls instead of playing audio
            await pg.evaluate("speechSynthesis.speak=u=>window.__tts.push({t:u.text,lang:u.lang,rate:u.rate});speechSynthesis.cancel=()=>{}")
            return pg
        W=lambda pg,ms=900:pg.wait_for_timeout(ms)
        alerts=lambda pg:pg.evaluate("S.al.filter(a=>!a.x).length")
        async def say(pg,u): await pg.click('nav button[data-t="0"]'); await W(pg); await pg.fill('#tx',u); await pg.press('#tx','Enter'); await W(pg)
        # F11 SOS cancelled during countdown sends nothing
        pg=await fresh(); a0=await alerts(pg); await pg.click('#help'); await W(pg,1500)
        cd=await pg.inner_text('#cd'); await pg.click('[data-a="soscan"]'); await W(pg,6000); a1=await alerts(pg)
        rec('SOS cancelled during the 5-second countdown sends nothing', a1==a0 and cd in '1234', f'countdown showed {cd}; alerts {a0} -> {a1} after 6 s')
        # F12 SOS not cancelled is sent when countdown ends
        pg=await fresh(); a0=await alerts(pg); await pg.click('#help'); await W(pg,3000); mid=await alerts(pg); await W(pg,3500); a1=await alerts(pg)
        rec('SOS left alone is sent only when the countdown ends', mid==a0 and a1==a0+1, f'alerts at 3 s={mid-a0}, at 6.5 s={a1-a0}')
        # F13 scanning mode highlights options in turn and one switch selects
        pg=await fresh(); await pg.evaluate("S.scs=1500;S.scan=1;scI=-1;save();renderAll();scStart()")
        await say(pg,'wawa'); seen=[]
        for _ in range(8):
            lab=await pg.evaluate("(document.querySelector('.scan')||{}).textContent||''"); seen.append(lab.strip()[:20])
            if 'Correct' in lab: break
            await W(pg,1500)
        moved=len(set(seen))>1; a0=await alerts(pg)
        await pg.click('#selbar'); await W(pg); a1=await alerts(pg)
        rec('One-button mode highlights options in turn and the switch selects the lit option', moved and a1==a0+1, f'highlight sequence {seen}; request sent after switch={a1-a0}')
        # F14 space bar acts as the switch
        await say(pg,'tv tv')
        for _ in range(8):
            lab=await pg.evaluate("(document.querySelector('.scan')||{}).textContent||''")
            if 'Not what' in lab: break
            await W(pg,1500)
        a0=await alerts(pg); await pg.evaluate("document.activeElement.blur()"); await pg.keyboard.press('Space'); await W(pg); st=await pg.inner_text('#stage'); a1=await alerts(pg)
        rec('The space bar works as the single switch', a1==a0 and ('mean' in st.lower() or 'teach' in st.lower()), f'selected "{lab.strip()[:20]}", sent={a1-a0}')
        # F15 spoken output: triggered, slowed, language of mode
        pg=await fresh(); await say(pg,'wawa'); en=await pg.evaluate("window.__tts.slice(-1)[0]")
        await pg.evaluate("ACT.lang();save();renderAll()"); await W(pg); await say(pg,'pani'); ur=await pg.evaluate("window.__tts.slice(-1)[0]")
        rec('Spoken output is triggered at rate 0.9 in the language of the mode', en and ur and abs(en['rate']-0.9)<1e-3 and en['lang']=='en-US' and ur['lang']=='ur-PK', f'English: {en}; Roman Urdu: {ur}')
        await b.close()
    json.dump(res,open(HERE/'functional2.json','w'),indent=1,ensure_ascii=False)
    print(sum(r['pass'] for r in res),'/',len(res))
asyncio.run(main())
