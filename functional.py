import asyncio, json
from playwright.async_api import async_playwright
from common import APP, HERE, launch_args

async def main():
    res=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(**launch_args())
        async def fresh():
            ctx=await b.new_context(viewport={'width':430,'height':900}); pg=await ctx.new_page()
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.goto(APP); await pg.wait_for_timeout(600); await pg.evaluate("S.voice=0"); return pg,errs
        W=lambda pg:pg.wait_for_timeout(900)
        async def tab(pg,t): await pg.click(f'nav button[data-t="{t}"]'); await W(pg)
        async def say(pg,u): await tab(pg,0); await pg.fill('#tx',u); await pg.press('#tx','Enter'); await W(pg)
        async def btn(pg,txt): await pg.locator('#stage button',has_text=txt).first.click(); await W(pg)
        sent=lambda pg:pg.evaluate("S.al.filter(a=>!a.x).length")
        def rec(name,ok,detail): res.append({'test':name,'pass':bool(ok),'detail':detail}); print('PASS' if ok else 'FAIL',name,'|',detail)

        # F1 confirmation required before any request
        pg,errs=await fresh(); await say(pg,'wawa'); a=await sent(pg)
        await btn(pg,'Correct'); b1=await sent(pg); await btn(pg,'Cancel this request'); c=await sent(pg)
        rec('Request is sent only after confirmation, and can be cancelled', a==0 and b1==1 and c==0, f'before={a}, after Correct={b1}, after cancel={c}')
        # F2 rejection sends nothing
        await say(pg,'tv tv'); await btn(pg,'Not what I meant'); st=await pg.inner_text('#stage')
        rec('"Not what I meant" sends nothing and offers alternatives or teaching', await sent(pg)==0 and ('teach' in st.lower() or 'mean' in st.lower()), st[:70].replace('\n',' / '))
        # F3 no response -> nothing sent
        await say(pg,'chai chai'); await pg.wait_for_timeout(31000)
        rec('No response within 30 s sends nothing', await sent(pg)==0, 'waited 31 s')
        # F4 repeated unknown phrase -> offer to learn
        await say(pg,'khirki kholo'); await say(pg,'khirki kholo'); st=await pg.inner_text('#stage')
        rec('Second occurrence of an unknown phrase triggers an offer to learn it','before' in st.lower(), st[:80].replace('\n',' / '))
        # F5 help-request permission off
        pg,errs=await fresh(); await pg.evaluate("S.p.help=0;save();renderAll()"); await say(pg,'wawa'); await btn(pg,'Correct'); st=await pg.inner_text('#stage')
        rec('With help requests switched off, a confirmed request is not sent', await sent(pg)==0 and 'not sent' in st.lower(), st[:80].replace('\n',' / '))
        # F6 caregiver suggestion stays pending until approval
        pg,errs=await fresh(); await tab(pg,2); await pg.fill('#gp','neend'); await pg.fill('#gm','I want to sleep'); await pg.click('[data-a="gs"]'); await W(pg)
        st=await pg.evaluate("(S.v.find(e=>e.ph=='neend')||{}).st"); usable=await pg.evaluate("interp('neend','P',A()).k")
        await tab(pg,0); await pg.locator('[data-a="ok"]').first.click(); await W(pg)
        st2=await pg.evaluate("(S.v.find(e=>e.ph=='neend')||{}).st"); usable2=await pg.evaluate("interp('neend','P',A()).k")
        rec('Caregiver suggestion is pending and unused until the patient approves it', st=='pending' and usable!='ok' and st2=='approved' and usable2=='ok', f'before: {st}/{usable}; after approval: {st2}/{usable2}')
        # F7 conflict: patient keeps own meaning
        await tab(pg,2); await pg.fill('#gp','wawa'); await pg.fill('#gm','I want juice'); await pg.click('[data-a="gs"]'); await W(pg)
        st=await pg.evaluate("(S.v.find(e=>e.ph=='wawa'&&e.me=='I want juice')||{}).st")
        await tab(pg,0); await pg.locator('[data-a="no"]').first.click(); await W(pg)
        keep=await pg.evaluate("interp('wawa','P',A()).e.me")
        rec('Conflicting suggestion is flagged and the patient can keep their own meaning', st=='conflict' and keep=='I want water', f'status={st}; meaning after "Keep mine"="{keep}"')
        # F8 suggestions switched off
        await pg.evaluate("S.p.sug=0;save();renderAll()"); await tab(pg,2); n=await pg.locator('#gp').count(); t2=await pg.inner_text('#t2')
        rec('With suggestions switched off, caregivers cannot suggest words', n==0 and 'turned suggestions off' in t2, f'suggestion input present={n>0}')
        # F9 vocabulary sharing off
        await pg.evaluate("S.p.vocab=0;save();renderAll()"); await tab(pg,2); t2=await pg.inner_text('#t2')
        rec('With vocabulary sharing off, caregivers cannot see the words', 'wawa' not in t2 and 'not shared' in t2, '"wawa" visible='+str('wawa' in t2))
        # F10 undo restores vocabulary
        pg,errs2=await fresh(); n0=await pg.evaluate("S.v.length")
        await tab(pg,1); await pg.fill('#np','sir dard'); await pg.fill('#nm','I have a headache'); await pg.click('[data-a="padd"]'); await W(pg)
        n1=await pg.evaluate("S.v.length"); await pg.click('[data-a="undo"]'); await W(pg); n2=await pg.evaluate("S.v.length")
        rec('Undo restores the vocabulary after a change', n1==n0+1 and n2==n0, f'{n0} -> {n1} -> {n2} entries')
        await b.close()
    json.dump(res,open(HERE/'functional.json','w'),indent=1)
    print(sum(r['pass'] for r in res),'/',len(res),'passed')
asyncio.run(main())
