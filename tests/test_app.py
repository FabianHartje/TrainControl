# Tests the app against a simulated hub. Setup: pip install playwright && playwright install chromium
import asyncio, tempfile
from pathlib import Path
from playwright.async_api import async_playwright
HTML = (Path(__file__).resolve().parent.parent / 'index.html').read_text(encoding='utf-8')
APP = 'https://train.test/'   # a web address, because stored values on file:// pages can get lost on a reload
OUT = tempfile.mkdtemp(prefix='train-')
FAKE = """
window.log=[];window.fail=false;window.now=()=>performance.now();
const ch=(u)=>{const t=new EventTarget();t.startNotifications=async()=>{window.notify=(a)=>{t.value=new DataView(Uint8Array.from(a).buffer);t.dispatchEvent(new Event('characteristicvaluechanged'))}};
 t.writeValueWithResponse=async b=>{if(window.busy)throw Error('busy');window.busy=true;await new Promise(r=>setTimeout(r,30));window.busy=false;if(window.fail||!dev.gatt.connected)throw Error('x');log.push([now(),[...b]])};return t};
const dev=new EventTarget();dev.name='JG_JMC-7034';
dev.gatt={connected:false,async connect(){if(window.fail)throw Error('range');this.connected=true;return{getPrimaryService:async()=>({getCharacteristic:async u=>ch(u)})}},disconnect(){this.connected=false}};
window.dev=dev;Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async o=>{window.asked=o;return dev}}});
"""
def ok(n,c,x=''): print('PASS' if c else 'FAIL',n,x)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport=dict(width=375,height=553),device_scale_factor=2,has_touch=True)
        pg=await c.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(FAKE)
        await pg.route(APP, lambda r: r.fulfill(body=HTML, content_type='text/html; charset=utf-8')); await pg.goto(APP)
        ok('version',await pg.inner_text('#home .ver')=='Version 10 · 28 Dec 2026')
        await pg.screenshot(path=f'{OUT}/s_home.png')
        await pg.tap('#connect'); await pg.wait_for_selector('#drive:not([hidden])')
        ok('asks by name only',await pg.evaluate('JSON.stringify(asked.filters)')=='[{"namePrefix":"JG_JMC"}]')
        L=lambda: pg.evaluate('log.map(x=>x[1])')
        last=lambda: pg.evaluate("log.at(-1)[1].map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase()")
        dots=lambda: pg.evaluate("[document.querySelectorAll('#fwd .on').length,document.querySelectorAll('#rev .on').length]")
        ok('first cmd stop',(await L())[0]==[0x5a,0x6b,2,0,5,0,0,0,0,1,0xcd])
        F=['5A6B0200050103000001D1','5A6B0200050114000001E2','5A6B0200050126000001F4','5A6B020005013B00000109','5A6B020005014C0000011A']
        R=['5A6B0200050203000001D2','5A6B0200050214000001E3','5A6B0200050226000001F5','5A6B020005023B0000010A','5A6B020005024C0000011B']
        for i,f in enumerate(F+[F[4]]):
            await pg.tap('#fwd'); await pg.wait_for_timeout(120); ok(f'fwd{i+1}',await last()==f and (await dots())==[min(i+1,5),0])
        await pg.tap('#rev'); await pg.wait_for_timeout(120); ok('rev slows',await last()==F[3])
        await pg.screenshot(path=f'{OUT}/s_drive.png')
        print('boxes',await pg.evaluate("['fwd','stop','rev'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.top|0,r.height|0,r.bottom|0]})"))
        await pg.tap('#stop'); await pg.wait_for_timeout(120); ok('stop',(await last()).endswith('CD') and await dots()==[0,0])
        await pg.tap('#rev'); await pg.wait_for_timeout(100); ok('pause blocks',await dots()==[0,0])
        await pg.wait_for_timeout(500)
        for i,f in enumerate(R):
            await pg.tap('#rev'); await pg.wait_for_timeout(120); ok(f'rev{i+1}',await last()==f)
        # hide
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))")
        await pg.wait_for_timeout(120); ok('hidden stops',(await last()).endswith('CD'))
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true})")
        await pg.wait_for_timeout(500)
        await pg.set_viewport_size(dict(width=320,height=480)); await pg.evaluate("rang.hidden=false")
        ok('v10 by gear, no battery',await pg.evaluate("(()=>{const a=v.getBoundingClientRect(),g=gear.getBoundingClientRect();return v.textContent=='v10'&&a.width>0&&g.left-a.right<12&&g.right<=320&&!document.getElementById('batt')})()"))
        await pg.screenshot(path=f'{OUT}/s_v.png',clip=dict(x=0,y=0,width=320,height=80)); await pg.evaluate("rang.hidden=true"); await pg.set_viewport_size(dict(width=375,height=553))
        # loss
        await pg.tap('#fwd'); await pg.tap('#fwd'); await pg.wait_for_timeout(150)
        await pg.evaluate("fail=true;dev.gatt.connected=false;dev.dispatchEvent(new Event('gattserverdisconnected'))")
        await pg.wait_for_timeout(200); ok('lost screen',await pg.is_visible('#lost')); await pg.screenshot(path=f'{OUT}/s_lost.png')
        n=len(await L()); await pg.evaluate('fail=false'); await pg.wait_for_selector('#drive:not([hidden])',timeout=5000)
        await pg.wait_for_timeout(500); a=(await L())[n:]; ok('reconnect only stop',len(a)>1 and all(x[5]==0 and x[6]==0 for x in a))
        ok('single loop', len(a)<=6, len(a))
        # settings
        g=await (await pg.query_selector('#gear')).bounding_box()
        await pg.mouse.move(g['x']+20,g['y']+20); await pg.mouse.down(); await pg.wait_for_timeout(1500); await pg.mouse.up()
        await pg.wait_for_timeout(1700); ok('short hold no settings',not await pg.is_visible('#settings'))
        await pg.mouse.down(); await pg.wait_for_timeout(3200); await pg.mouse.up(); ok('hold opens',await pg.is_visible('#settings'))
        await pg.screenshot(path=f'{OUT}/s_set.png')
        ok('step5 capped',await pg.is_disabled('#steps .row:nth-child(5) button:last-child'))
        for i in range(4,0,-1):
            while not await pg.is_disabled(f'#steps .row:nth-child({i}) button:last-child'): await pg.click(f'#steps .row:nth-child({i}) button:last-child')
        await pg.check('#swap'); await pg.click('#done'); await pg.wait_for_timeout(500)
        await pg.tap('#fwd'); await pg.wait_for_timeout(120); ok('swap + max',await last()==R[4],await last())
        ok('never >76',max(max(x[6],x[8]) for x in await L())==76)
        gaps=await pg.evaluate("Math.max(...log.slice(-8).map((x,i,a)=>i?x[0]-a[i-1][0]:0))"); print('gap',gaps)
        # idle
        await pg.evaluate("lastTap=Date.now()-6*60e3"); await pg.wait_for_timeout(400); ok('idle stops',(await last()).endswith('CD'))
        await pg.reload(); ok('settings persist',await pg.evaluate("cfg.swap&&cfg.steps[0]==30"))
        # Rangiermode
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.tap('#connect'); await pg.wait_for_selector('#drive:not([hidden])')
        async def at(i):
            q=await (await pg.query_selector(i)).bounding_box(); await pg.mouse.move(q['x']+q['width']/2,q['y']+q['height']/2)
        for i,dr in (('#fwd',1),('#rev',2)):
            await pg.wait_for_timeout(600); await at(i); m=await pg.evaluate('log.length'); await pg.mouse.down(); await pg.wait_for_timeout(1800)
            if dr==1: await pg.screenshot(path=f'{OUT}/s_rang.png')
            x=await pg.evaluate(f'log.slice({m})'); on=sum(b[0]-a[0] for a,b in zip(x,x[1:]) if a[1][6]); tot=x[-1][0]-x[0][0]
            ok('hold creeps '+i,{(y[1][5],y[1][6]) for y in x}=={(0,0),(dr,3)} and await pg.is_visible('#rang'),f'on {on/tot:.0%}')
            await pg.evaluate("window.T=now()"); await pg.mouse.up(); await pg.wait_for_timeout(700)
            x=await pg.evaluate('log.filter(e=>e[0]>T).map(e=>e[1][6])'); ok('release stops '+i,all(v==0 for v in x[1:]) and x[-1]==0 and not await pg.is_visible('#rang') and await dots()==[0,0],x)
        # re-hold inside the pause starts after it; tap = step 1; hold while moving = one step
        await at('#fwd'); await pg.mouse.down(); await pg.wait_for_timeout(500); await pg.mouse.up(); await pg.mouse.down(); await pg.wait_for_timeout(200)
        ok('pause respected',await pg.evaluate('pos')==0); await pg.wait_for_timeout(450); ok('then creeps',await pg.evaluate('pos')==.5)
        await pg.evaluate("halt()"); await pg.wait_for_timeout(700); ok('stop beats hold',await pg.evaluate('pos')==0); await pg.mouse.up(); await pg.wait_for_timeout(200); ok('up after stop',await pg.evaluate('pos')==0)
        await pg.wait_for_timeout(500); await pg.tap('#fwd'); await pg.wait_for_timeout(120); ok('tap = step 1',await pg.evaluate('pos')==1 and await last()==F[0])
        await pg.mouse.down(); await pg.wait_for_timeout(1500); ok('hold moving = 1 step',await pg.evaluate('pos')==2); await pg.mouse.up(); await pg.wait_for_timeout(200); ok('hold moving stops on release',await pg.evaluate('pos')==0)
        await pg.evaluate("halt()"); await pg.wait_for_timeout(600); await pg.mouse.down(); await pg.wait_for_timeout(500); await pg.evaluate("window.dispatchEvent(new Event('blur'))"); ok('blur stops',await pg.evaluate('pos')==0); await pg.mouse.up()
        await pg.wait_for_timeout(600); await pg.mouse.down(); await pg.wait_for_timeout(400); await pg.evaluate("fail=true"); await pg.wait_for_timeout(700); ok('lost in rangier',await pg.is_visible('#lost')); await pg.evaluate("fail=false"); await pg.wait_for_timeout(1500); ok('reconnect stays stopped',await pg.evaluate('pos')==0); await pg.mouse.up()
        await pg.evaluate("drawSettings();show('settings');settings.scrollTo(0,300)"); await pg.screenshot(path=f'{OUT}/s_slow.png'); await pg.evaluate("save()"); await pg.reload()
        for a,w in (((60,240),[150,50]),((90,200),[90,200])):
            await pg.evaluate(f"localStorage.setItem('train-remote',JSON.stringify({{steps:[1,8,15,23,30],port:'A',push:{a[0]},gap:{a[1]}}}))"); await pg.reload()
            ok('saved values '+str(a),await pg.evaluate('[cfg.push,cfg.gap]')==w)
        await pg.set_viewport_size(dict(width=320,height=480)); await pg.tap('#try'); await pg.screenshot(path=f'{OUT}/s_small.png')
        print('Page errors:',errs,'- screenshots in',OUT); await b.close()
if __name__=='__main__': asyncio.run(main())
