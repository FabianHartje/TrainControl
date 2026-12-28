# Tests the app against a simulated LEGO Powered Up hub. Same setup as test_app.py.
import asyncio, tempfile
from pathlib import Path
from playwright.async_api import async_playwright
from test_app import FAKE as JMC, ok
HTML = (Path(__file__).resolve().parent.parent / 'index.html').read_text(encoding='utf-8')
APP = 'https://train.test/'
OUT = tempfile.mkdtemp(prefix='train-lego-')
# motors: the ports with a motor. Only those report a command back, as the real hub is documented to do.
FAKE = """
window.log=[];window.motors=[0];window.gone=false;window.mute=false;window.now=()=>performance.now();
const S='00001623-1212-efde-1623-785feabcd123',C='00001624-1212-efde-1623-785feabcd123';
const mk=()=>{const t=new EventTarget();let on=false;t.startNotifications=async()=>{on=true};
 window.notify=a=>{if(!on)return;t.value=new DataView(Uint8Array.from(a).buffer);t.dispatchEvent(new Event('characteristicvaluechanged'))};
 t.writeValueWithResponse=async()=>{throw Error('not supported')};t.writeValue=t.writeValueWithResponse;
 t.writeValueWithoutResponse=async b=>{if(gone||!dev.gatt.connected)throw Error('x');b=[...b];log.push([now(),b]);
  if(b[2]==0x81&&motors.includes(b[3])&&!mute)setTimeout(()=>notify([5,0,0x82,b[3],0x0A]),30)};return t};
const dev=new EventTarget();dev.name='HUB NO.4';
dev.gatt={connected:false,async connect(){if(gone)throw Error('range');this.connected=true;return{get connected(){return dev.gatt.connected},
 getPrimaryService:async s=>{if(s!=S)throw Error('NotFoundError');return{getCharacteristic:async c=>{if(c!=C)throw Error('NotFoundError');return mk()}}}}},disconnect(){this.connected=false}};
window.dev=dev;Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async o=>{window.asked=o;return dev}}});
"""
cmd = lambda port, power: [8, 0, 0x81, port, 0x11, 0x51, 0, power & 255]
signed = lambda b: b - 256 if b > 127 else b

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def fresh(script):
            c = await b.new_context(viewport=dict(width=375, height=553), device_scale_factor=2, has_touch=True)
            pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(script)
            await pg.route(APP, lambda r: r.fulfill(body=HTML, content_type='text/html; charset=utf-8'))
            await pg.goto(APP); return pg, errs
        pg, errs = await fresh(FAKE)
        js, wait = pg.evaluate, pg.wait_for_timeout
        async def connect(): await pg.tap('#lego'); await pg.wait_for_selector('#drive:not([hidden])')
        last = lambda: js('log.at(-1)[1]')
        dots = lambda: js("[document.querySelectorAll('#fwd .on').length,document.querySelectorAll('#rev .on').length]")
        amber = lambda: js("dot.classList.contains('wait')")
        await connect()
        f = await js('asked.filters')
        ok('asks for LEGO hubs only', f == [{'services': ['00001623-1212-efde-1623-785feabcd123']}], f)
        ok('first command is Stop', (await js('log[0][1]')) == cmd(0, 0))
        n = await js('log.length'); await pg.tap('#fwd'); await wait(700); x = await js(f'log.slice({n})'); x = x[next(i for i, e in enumerate(x) if e[1][7]):]
        push = [e for e in x if e[1][7] == 40]; ok('starts with one short push', x[0][1] == cmd(0, 40) and len(push) == 1 and 230 < x[1][0] - x[0][0] < 400 and all(e[1] == cmd(0, 25) for e in x[1:]), [e[1][7] for e in x])
        await js('halt()'); await wait(700); await pg.tap('#fwd'); await wait(60); t = await js('(halt(),now())'); await wait(120)
        x = await js(f'log.filter(e=>e[0]>={t}-1)'); ok('Stop cuts the starting push short', x[0][1] == cmd(0, 0) and x[0][0] - t < 60); await wait(600)
        steps = [25, 31, 37, 43, 50]
        for i, v in enumerate(steps + [50]):
            await pg.tap('#fwd'); await wait(450 if i == 0 else 150); ok(f'forward {i + 1}', await last() == cmd(0, v) and await dots() == [min(i + 1, 5), 0], await last())
        ok('lamp is green', not await amber())
        await pg.tap('#stop'); await wait(120); ok('Stop', await last() == cmd(0, 0) and await dots() == [0, 0])
        await wait(500)
        for i, v in enumerate(steps):
            await pg.tap('#rev'); await wait(450 if i == 0 else 150); ok(f'reverse {i + 1}', await last() == cmd(0, -v), await last())
        # Stop does not wait for a missing report
        await js('mute=true'); await wait(260); t = await js("(halt(),now())"); await wait(100)
        x = await js(f'log.find(e=>e[0]>={t}-1)'); ok('Stop goes out while a report is missing', x and x[1] == cmd(0, 0) and x[0] - t < 60, x and x[0] - t)
        await js('mute=false'); await wait(600)
        # hold: Rangiermode pulses, release stops
        q = await pg.locator('#fwd').bounding_box(); await pg.mouse.move(q['x'] + 100, q['y'] + 60)
        n = await js('log.length'); await pg.mouse.down(); await wait(1500)
        ok('hold pulses', {e[1][7] for e in await js(f'log.slice({n})')} == {0, 30, 40} and await pg.is_visible('#rang'))
        await pg.mouse.up(); await wait(150); ok('release stops', await last() == cmd(0, 0))
        # program
        await wait(500); await js("cfg.bar=1;steps=[{id:91,kind:'f',bars:1,slow:false},{id:92,kind:'r',bars:1,slow:false}];setView('prog');draw()")
        n = await js('log.length'); await pg.tap('#go'); await wait(3400); seen = []
        for _, d in await js(f'log.slice({n})'):
            if not seen or seen[-1] != signed(d[7]): seen.append(signed(d[7]))
        ok('program runs', [v for i, v in enumerate(seen) if i or v] == [40, 25, 0, -40, -25, 0], seen); await js("setView('drive')")
        # a silent hub and a lost connection
        await pg.tap('#fwd'); await wait(200); await js('mute=true'); await wait(2600); ok('silent hub shows the red screen', await pg.is_visible('#lost'))
        await wait(4500); ok('red until the hub confirms Stop', await pg.is_visible('#lost'))
        await js('mute=false'); await pg.wait_for_selector('#drive:not([hidden])', timeout=6000); await wait(300); ok('stays stopped after it', await js('pos') == 0 and await last() == cmd(0, 0))
        await pg.tap('#fwd'); await wait(200); await js("gone=true;dev.gatt.connected=false;dev.dispatchEvent(new Event('gattserverdisconnected'))"); await wait(150)
        ok('lost connection shows the red screen', await pg.is_visible('#lost')); n = await js('log.length'); await js('gone=false')
        await pg.wait_for_selector('#drive:not([hidden])', timeout=6000); await wait(500); a = await js(f'log.slice({n})')
        ok('reconnect sends only Stop', len(a) > 1 and all(e[1] == cmd(0, 0) for e in a))
        # unplugging the motor, and an empty port, are not a lost connection
        await js('motors=[];notify([5,0,4,0,0])'); await wait(2500); ok('unplugged motor: amber, not lost', await amber() and not await pg.is_visible('#lost'))
        await js('motors=[0]'); await wait(700); ok('plugged in again: green', not await amber())
        await js("drawSettings();show('settings')")
        ok('ports A and B only', await js("[...document.querySelector('#port').options].map(o=>o.value).join('')") == 'AB' and await pg.inner_text('#hubname') == 'LEGO Powered Up hub')
        await js("document.querySelector('#hubname').scrollIntoView({block:'center'})"); await pg.screenshot(path=f'{OUT}/settings.png')
        await pg.select_option('#port', 'B'); await pg.check('#swap'); await wait(2500); ok('empty port is not lost', not await pg.is_visible('#lost'))
        await js('motors=[1]')
        for i in range(4, 0, -1):
            while not await pg.is_disabled(f'#steps .row:nth-child({i}) button:last-child'): await pg.click(f'#steps .row:nth-child({i}) button:last-child')
        await pg.click('#done'); await wait(700); await pg.tap('#fwd'); await wait(150); ok('port B, swapped, all steps at the maximum', await last() == cmd(1, -50), await last())
        await js('cfg.steps[0]=99'); await wait(400); ok('a wrong setting is still capped', await last() == cmd(1, -50)); await js('cfg.steps[0]=50')
        ok('never above 50%', max(abs(signed(e[1][7])) for e in await js('log')) == 50)
        await js('bye()'); await wait(400); ok('disconnect sends Stop last', await last() == cmd(1, 0) and await pg.is_visible('#home'))
        # each hub keeps its own values
        await pg.reload(); ok('JG_JMC values untouched', await js("hub=='jmc'&&cfg.port=='A'&&!cfg.swap&&cfg.steps.join()=='1,8,15,23,30'"))
        await js('motors=[1]'); await connect(); ok('LEGO values kept', await js("hub=='lego'&&cfg.port=='B'&&cfg.swap&&cfg.steps[0]==50"))
        await js("drawSettings();document.querySelector('#reset').click()"); ok('reset uses LEGO speeds', await js("cfg.steps.join()") == '25,31,37,43,50' and await js('TUNING.lego.steps[0]') == 25)
        await js("localStorage.setItem('train-remote',JSON.stringify({lego:{steps:[18,21,24,27,30],power:18,port:'B',swap:true}}))"); await pg.reload()
        ok('untouched version 8 speeds move up', await js("tuning.lego.steps.join()=='25,31,37,43,50'&&tuning.lego.power==30&&tuning.lego.port=='B'&&tuning.lego.swap"))
        ok('no page errors', not errs, errs)
        # a version 7 phone with the other hub
        pg, errs = await fresh(JMC)
        await pg.evaluate("localStorage.setItem('train-remote',JSON.stringify({steps:[2,9,16,24,29],port:'C',swap:true,sound:true,power:2,push:100,gap:70,prog:true,bar:3,hare:2}))"); await pg.reload()
        await pg.tap('#connect'); await pg.wait_for_selector('#drive:not([hidden])')
        ok('version 7 settings survive', await pg.evaluate("hub=='jmc'&&cfg.steps.join()=='2,9,16,24,29'&&cfg.port=='C'&&cfg.swap&&cfg.sound&&cfg.power==2&&cfg.push==100&&cfg.gap==70&&cfg.bar==3&&cfg.hare==2"))
        ok('JG_JMC frames unchanged', (await pg.evaluate('log[0][1]'))[:2] == [0x5A, 0x6B]); ok('no page errors (JG_JMC)', not errs, errs)
        print('Screenshots in', OUT); await b.close()
if __name__ == '__main__': asyncio.run(main())
