# Tests the program view, the slider and the buttons against the simulated hub from test_app.py. Same setup.
import asyncio, json, tempfile
from pathlib import Path
from playwright.async_api import async_playwright
from test_app import FAKE, ok
HTML = (Path(__file__).resolve().parent.parent / 'index.html').read_text(encoding='utf-8')
APP = 'https://train.test/'   # a web address, because stored values on file:// pages can get lost on a reload
OUT = tempfile.mkdtemp(prefix='train-program-')
S = lambda text: [dict(kind=x[0], bars=int(x[1]), slow=x.endswith('s')) for x in text.split()]

class App:
    """One page with the train connected, and optionally a stored program and settings."""
    async def open(self, b, size=(375, 553), steps='', repeat=False, prog=True, **cfg):
        c = await b.new_context(viewport=dict(width=size[0], height=size[1]), device_scale_factor=2, has_touch=True)
        self.pg = pg = await c.new_page(); self.errs = []; pg.on('pageerror', lambda e: self.errs.append(str(e)))
        await pg.add_init_script(FAKE)
        store = {'train-program': dict(steps=S(steps), repeat=repeat), 'train-remote': dict(steps=[1, 8, 15, 23, 30], **{'bar': 1, **cfg})}
        await pg.route(APP, lambda r: r.fulfill(body=HTML, content_type='text/html; charset=utf-8'))
        await pg.goto(APP); await self.js('for(const [k,v] of Object.entries(%s))localStorage.setItem(k,JSON.stringify(v))' % json.dumps(store))
        await self.reload(); await self.connect(prog); return self
    async def connect(self, prog=True):
        await self.pg.tap('#connect'); await self.pg.wait_for_selector('#drive:not([hidden])')
        if prog: await self.pg.tap('#mode')
    async def reload(self): await self.pg.reload()
    def js(self, x): return self.pg.evaluate(x)
    def wait(self, ms): return self.pg.wait_for_timeout(ms)
    def steps(self): return self.js("steps.map(s=>s.kind+s.bars+(s.slow?'s':'')).join(' ')")
    async def mid(self, sel, n=0):
        q = await self.pg.locator(sel).nth(n).bounding_box(); return q['x'] + q['width'] / 2, q['y'] + q['height'] / 2
    async def drag(self, a, z, up=True):
        m = self.pg.mouse; await m.move(*a); await m.down()
        for i in range(1, 9): await m.move(a[0] + (z[0] - a[0]) * i / 8, a[1] + (z[1] - a[1]) * i / 8)
        await self.wait(220)
        if up: await m.up()
    async def slot(self, i):   # where the finger must be to drop a block on place i
        x, y = await self.mid('.slot', i); return x, y + 38
    async def runs(self, since=0):   # the drive commands as [direction, speed, first time, last time]
        out = []
        for t, d in await self.js(f'log.slice({since})'):
            k = [d[5], d[6]]
            if out and out[-1][:2] == k: out[-1][3] = t
            else: out.append(k + [t, t])
        return out
    async def shot(self, n): await self.pg.screenshot(path=f'{OUT}/{n}.png')

LAYOUT = """()=>{const W=innerWidth,H=innerHeight,bad=[];const vis=e=>e.getClientRects().length&&getComputedStyle(e).visibility!='hidden';
const b=[...document.querySelectorAll('#prog button,#drive button,#slider,#now')].filter(vis).map(e=>[e,e.getBoundingClientRect()]);
for(const [e,r] of b){if(r.left<0||r.top<0||r.right>W+.5||r.bottom>H+.5)bad.push('out '+(e.id||e.ariaLabel));if(r.width<44||r.height<44)bad.push('small '+(e.id||e.ariaLabel)+' '+r.width+'x'+r.height)}
for(const [e,r] of b)for(const [f,q] of b)if(e!==f&&r.left<q.right-1&&q.left<r.right-1&&r.top<q.bottom-1&&q.top<r.bottom-1)bad.push('overlap '+(e.id||e.ariaLabel)+'/'+(f.id||f.ariaLabel));
const st=document.querySelector('#pstop').getBoundingClientRect();if(vis(document.querySelector('#prog'))&&st.height<160)bad.push('stop '+st.height);
if(document.documentElement.scrollHeight>H||document.documentElement.scrollWidth>W)bad.push('scrolls');return bad}"""

async def building(b):
    a = await App().open(b); pg = a.pg
    await a.shot('1_empty'); ok('B9 hand shown', await pg.is_visible('#hand'))
    n = await a.js('log.length'); await pg.tap('#go'); ok('R7 tray wiggles', await a.js("tray.classList.contains('wiggle')")); await a.wait(300)
    ok('R7 empty Go sends only Stop', all(x[1][5] == 0 for x in await a.js(f'log.slice({n})')) and not await pg.is_visible('#hand'))
    f, r, w = [await a.mid(f'#blocks [data-kind={k}]') for k in 'frw']
    await a.drag(f, await a.slot(0)); ok('B1 drag adds', await a.steps() == 'f2', await a.steps())
    await pg.tap('#blocks [data-kind=w]'); ok('B5 tap adds at the end', await a.steps() == 'f2 w2', await a.steps())
    await a.drag(r, await a.slot(1), up=False); await a.shot('2_drag')
    ok('B7 gap opens, block above finger', await a.js("[...document.querySelectorAll('.slot')].findIndex(s=>s.classList.contains('gap'))==1&&ghost.getBoundingClientRect().bottom<%f" % ((await a.slot(1))[1] + 12)))
    await pg.mouse.up(); ok('B1 inserts between', await a.steps() == 'f2 r2 w2', await a.steps()); await a.wait(250)
    await a.drag(await a.mid('#cells .blk', 0), await a.slot(2)); ok('B2 moves', await a.steps() == 'r2 w2 f2', await a.steps()); await a.wait(250)
    await a.drag(await a.mid('#cells .blk', 0), await a.mid('#go')); ok('B4 slip goes back', await a.steps() == 'r2 w2 f2', await a.steps()); await a.wait(250)
    await a.drag(f, await a.mid('#pstop')); ok('B4 slip from tray adds nothing', await a.steps() == 'r2 w2 f2')
    await a.drag(await a.mid('#cells .blk', 1), await a.mid('#tray'), up=False); await a.shot('3_basket'); ok('B3 basket shown', await pg.is_visible('#bin.hot'))
    await pg.mouse.up(); ok('B3 basket removes', await a.steps() == 'r2 f2', await a.steps()); await a.wait(250)
    await pg.tap('#cells .blk >> nth=0'); ok('B6 tools shown', await pg.is_visible('#tools') and not await pg.is_visible('#blocks')); await a.shot('4_selected')
    ok('layout selected', not await a.js(LAYOUT), await a.js(LAYOUT))
    for _ in range(3): await pg.tap('#more')
    ok('B6 more, at most 5', await a.steps() == 'r5 f2' and await pg.is_disabled('#more'), await a.steps())
    for _ in range(4): await pg.tap('#less')
    await pg.tap('#pet'); ok('B6 less and snail', await a.steps() == 'r1s f2' and await pg.is_disabled('#less'), await a.steps())
    await pg.tap('#cells .blk >> nth=0'); ok('B6 tap again closes', await pg.is_visible('#blocks'))
    await pg.tap('#cells .blk >> nth=1'); await pg.touchscreen.tap(*(await a.mid('.slot', 6))); ok('B6 tap on track closes', await pg.is_visible('#blocks'))
    await pg.tap('#cells .blk >> nth=1'); await pg.tap('#remove'); ok('B6 basket removes', await a.steps() == 'r1s', await a.steps())
    label = await pg.get_attribute('#cells .blk', 'aria-label'); ok('A1 label', label == 'Step 1 of 1, Reverse, 1 second, snail', label)
    while await a.js('steps.length') < 8: await pg.tap('#blocks [data-kind=f]')
    await pg.tap('#blocks [data-kind=f]'); await a.drag(r, await a.slot(3)); ok('B8 at most 8', await a.js("steps.length==8&&tray.classList.contains('full')&&!document.getElementById('ghost')"))
    await pg.tap('#repeat'); await a.wait(250); await a.shot('5_full'); ok('layout full', not await a.js(LAYOUT), await a.js(LAYOUT))
    await pg.tap('#empty'); ok('B10 empties', await a.steps() == '' and await pg.get_attribute('#empty', 'aria-label') == 'Undo'); await pg.tap('#empty'); ok('B10 undo', await a.js('steps.length') == 8)
    await pg.tap('#empty'); await a.wait(5200); ok('B10 undo ends after 5 s', not await pg.is_visible('#empty'))
    await pg.focus('#blocks [data-kind=f]'); await pg.keyboard.press('Enter'); await pg.focus('#blocks [data-kind=w]'); await a.wait(1100); await pg.keyboard.press('Enter')
    await pg.focus('#cells .blk >> nth=0'); await pg.keyboard.press('ArrowRight'); ok('A3 arrows move, focus stays', await a.steps() == 'w2 f2' and await a.js("document.activeElement.dataset.kind=='f'"), await a.steps())
    await pg.keyboard.press('Delete'); ok('A3 delete', await a.steps() == 'w2', await a.steps())
    await a.reload(); ok('B11 kept', await a.steps() == 'w2' and await a.js('repeat'))
    await a.js("localStorage.setItem('train-program',JSON.stringify({steps:[{kind:'x'},null,{kind:'f',bars:99,slow:1},{kind:'toString'},...Array(12).fill({kind:'r',bars:3})]}))"); await a.reload()
    ok('B11 bad data dropped', await a.steps() == 'f2 ' + ' '.join(['r3'] * 7), await a.steps())
    ok('no page errors, building', not a.errs, a.errs)

async def running(b):
    a = await App().open(b, steps='f2 w1 r2'); pg = a.pg; n = await a.js('log.length')
    x, y = await a.mid('#go'); await pg.touchscreen.tap(x, y); await pg.touchscreen.tap(x, y); await a.wait(400); ok('X6 double tap keeps running', await a.js('!!run')); await a.wait(200)
    await a.shot('6_run'); ok('layout running', not await a.js(LAYOUT), await a.js(LAYOUT)); ok('X1 stop grows', await a.js('pstop.getBoundingClientRect().height') > 200)
    before = await a.steps(); await a.drag(await a.mid('#cells .blk', 0), await a.slot(2)); ok('R6 locked', await a.steps() == before and await a.js('sel===null&&!drag'))
    ok('R3 one step ringed', await pg.locator('#cells .now').count() == 1)
    await pg.wait_for_function('!run', timeout=9000); await a.wait(400); z = await a.runs(n); z = z[1:] if z[0][0] == 0 else z
    ok('R1 order, ends stopped', [q[:2] for q in z] == [[1, 3], [0, 0], [2, 3], [0, 0]], [q[:2] for q in z])
    t = [z[i + 1][2] - z[i][2] for i in range(3)]; ok('R4 times within 0.3 s', all(abs(q - e) < 300 for q, e in zip(t, (2000, 1000, 2000))), [round(q) for q in t]); ok('R1 tray back', await pg.is_visible('#blocks'))
    ok('no page errors, running', not a.errs, a.errs)

async def turning(b):
    a = await App().open(b, steps='f1 r1 f1s f1', repeat=True, hare=5); pg = a.pg; await a.js('cfg.steps=[30,30,30,30,30]'); n = await a.js('log.length'); await pg.tap('#go'); await a.wait(9500)
    ok('R2 repeats', await a.js('!!run')); z = await a.runs(n)
    # snail pulses contain short stops, so look only at changes of direction
    drive = [q for q in z if q[0]]; gaps = [k[2] - p[3] for p, k in zip(drive, drive[1:]) if p[0] != k[0]]; stops = []
    for i, q in enumerate(z[1:-1], 1):
        if q[0] == 0 and {z[i - 1][0], z[i + 1][0]} == {1, 2}: stops.append(z[i + 1][2] - q[2])
    ok('R5 half a second of Stop before turning', len(stops) >= 3 and len(stops) == len(gaps) and min(stops) >= 500, [round(q) for q in stops])
    ok('X5 never above 76', max(q[1] for q in z) == 76); ok('snail pulses', sum(q[:2] == [1, 3] for q in z) > 3)
    await pg.tap('#pstop'); await a.wait(100); n = await a.js('log.length'); await a.wait(1500)
    ok('X2 stop ends it', not await a.js('run') and all(q[0] == 0 for q in await a.runs(n))); await pg.tap('#go'); await a.wait(150); ok('X2 starts at step 1', await a.js('run.i') == 0)
    await a.js('lastTap=Date.now()-6*60e3'); await a.wait(500); ok('R8 ends after 5 minutes', not await a.js('run') and (await a.runs())[-1][0] == 0)
    ok('no page errors, turning', not a.errs, a.errs)

async def joining(b):
    a = await App().open(b, steps='f1 f1 r1'); n = await a.js('log.length'); await a.pg.tap('#go'); await a.pg.wait_for_function('!run', timeout=8000); z = [q for q in await a.runs(n) if q[0]]
    ok('R5 same direction joins', len(z) == 2 and abs(z[0][3] - z[0][2] - 2000) < 350, [round(q[3] - q[2]) for q in z])
    await a.pg.tap('#pstop'); await a.wait(100)   # Stop, then Go at once: still waits out the pause
    await a.js("steps=[{id:900,kind:'f',bars:1,slow:false}];draw();move(-1)"); await a.wait(150); n = await a.js('log.length'); await a.pg.tap('#pstop'); await a.pg.tap('#go'); await a.wait(1000)
    z = await a.runs(n); i = [k for k, q in enumerate(z) if q[0] == 0][0]; ok('Go right after Stop waits', z[i + 1][0] == 1 and z[i + 1][2] - z[i][2] > 430, z[i + 1][2] - z[i][2])
    await a.js("steps=[{id:901,kind:'w',bars:5,slow:false}];repeat=true;halt()"); await a.pg.tap('#go'); await a.wait(200); await a.js('lastTap=Date.now()-6*60e3'); await a.wait(400); ok('R8 also when only waiting', not await a.js('run'))

async def ending(b):
    a = await App().open(b, steps='f1 f5 r5'); pg = a.pg; gone = lambda: a.js("run===null&&pos===0")
    await pg.tap('#go'); await a.wait(1300); await a.js("fail=true;dev.gatt.connected=false;dev.dispatchEvent(new Event('gattserverdisconnected'))"); await a.wait(150)
    ok('X4 lost screen', await pg.is_visible('#lost')); n = await a.js('log.length'); await a.js('fail=false'); await pg.wait_for_selector('#prog:not([hidden])', timeout=5000); await a.wait(1500)
    ok('X4 stays stopped, blocks kept', await gone() and all(q[0] == 0 for q in await a.runs(n)) and await a.steps() == 'f1 f5 r5')
    await pg.tap('#go'); await a.wait(200); await a.js("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); await a.wait(100)
    ok('X4 hidden stops', await gone() and (await a.runs())[-1][0] == 0); await a.js("Object.defineProperty(document,'hidden',{value:false,configurable:true})"); await a.wait(600)
    await pg.tap('#go'); await a.wait(200); await pg.tap('#mode'); await a.wait(100); ok('X3 switching stops', await gone() and await pg.is_visible('#drive') and (await a.runs())[-1][0] == 0); await a.wait(500)
    await pg.tap('#fwd'); await a.wait(100); await pg.tap('#mode'); await a.wait(100); ok('X3 switching back stops', await gone() and await pg.is_visible('#prog') and (await a.runs())[-1][0] == 0)
    await a.drag(await a.mid('#cells .blk', 0), await a.slot(2), up=False); n = await a.js('log.length')
    await a.js("pstop.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:77,isPrimary:false}))"); await a.wait(100)
    ok('X1 stop during a drag', await a.js('drag===null&&!document.getElementById("ghost")') and await a.steps() == 'f1 f5 r5' and (await a.runs(n))[-1][0] == 0); await pg.mouse.up(); ok('block went back', await a.steps() == 'f1 f5 r5')
    await a.js("drawSettings();show('settings')"); await pg.uncheck('#showprog'); await a.shot('7_settings'); await pg.click('#progset .row:nth-child(1) button:last-child'); await pg.click('#progset .row:nth-child(2) button:last-child'); await pg.click('#done')
    ok('PS1 hides the button', await pg.is_visible('#drive') and not await pg.is_visible('#mode')); await a.reload(); ok('PS2, PS3 kept', await a.js('cfg.bar==2&&cfg.hare==2&&cfg.prog===false'), await a.js('[cfg.bar,cfg.hare,cfg.prog]'))
    ok('no page errors, ending', not a.errs, a.errs)

async def buttons(b):
    a = await App().open(b, prog=False, slider=True); pg = a.pg; m = pg.mouse; pos = lambda: a.js('pos'); x, y = await a.mid('#fwd')
    ok('C1 starts with the buttons', await a.js('cfg.lever') is False and await pg.is_visible('#fwd') and not await pg.is_visible('#slider'))
    await m.move(x, y); await m.down(); await a.wait(600); ok('C2 long press is Rangiermode', await pos() == .5 and await pg.is_visible('#rang')); await m.move(x, y - 50); await a.wait(80); ok('C2 sliding changes nothing', await pos() == .5 and not await pg.is_visible('#slider'))
    await m.up(); await a.wait(80); ok('C2 release stops', await pos() == 0); await a.wait(500); await pg.tap('#fwd'); await a.wait(80); ok('C2 tap keeps driving', await pos() == 1)
    await pg.tap('#control'); await a.wait(100); ok('C4 switching stops', await pos() == 0 and await a.js('aim') == 0)
    ok('C1 slider replaces all three buttons', await pg.is_visible('#slider') and not any([await pg.is_visible(i) for i in ('#fwd', '#stop', '#rev')])); await pg.tap('#control'); await a.wait(80); ok('C1 and back', all([await pg.is_visible(i) for i in ('#fwd', '#stop', '#rev')]))
    await pg.tap('#control'); await a.reload(); await a.connect(False); ok('C3 choice is kept', await pg.is_visible('#slider') and await pos() == 0); await a.js("useHub('lego')"); ok('C3 same for both hubs', await a.js('cfg.lever') is True); await a.js("useHub('jmc')")
    for w, h in ((375, 553), (320, 480), (430, 800), (768, 900)):
        await pg.set_viewport_size(dict(width=w, height=h)); await a.js('rang.hidden=false'); await a.shot(f'12_slider_{w}'); ok(f'slider screen fits {w}', not await a.js(LAYOUT) and await a.js('bar.scrollWidth<=bar.clientWidth'), await a.js(LAYOUT))
    await pg.tap('#mode'); ok('C1 not in the program view', not await pg.is_visible('#control')); ok('no page errors, buttons', not a.errs, a.errs)

async def slider(b):
    a = await App().open(b, prog=False, lever=True); pg = a.pg; m = pg.mouse; pos = lambda: a.js('pos'); aim = lambda: a.js('aim'); x, _ = await a.mid('#slider')
    r = await pg.locator('#slider').bounding_box(); ys = [r['y'] + 62 + (r['height'] - 124) * (12 - i) / 12 for i in range(13)]
    await a.shot('9_slider_stop'); await m.move(x, ys[6] + 25); await m.down(); await a.wait(80); ok('H1 taking the knob does nothing', await pos() == 0 and await aim() == 0); await m.move(x, ys[7] + 25); await a.wait(80); ok('H1 first mark is Rangiermode', await pos() == .5 and await pg.is_visible('#rang')); seen = []
    for i in range(8, 13): await m.move(x, ys[i] + 25); await a.wait(80); seen.append((await pos(), (await a.runs())[-1][:2]))
    ok('H2 up is faster at once', seen == [(i, [1, v]) for i, v in zip(range(1, 6), (3, 20, 38, 59, 76))], seen); await m.move(x, 2); await a.wait(60); ok('H2 stops at step 5', await pos() == 5)
    await m.move(x, ys[9] + 25); await a.wait(250); ok('H2 down is slower at once', await pos() == 2 and await a.js("rail.querySelectorAll('i.on').length") == 3); await a.shot('10_slider'); n = await a.js('log.length')
    await m.move(x, ys[3] + 25); await a.wait(80); ok('H3 stops before turning', await pos() == 0 and await aim() == -2); await a.wait(600); ok('H3 then reverses', await pos() == -2)
    z = await a.runs(n); k = [i for i, q in enumerate(z) if q[0] == 0]; ok('H3 half a second of Stop', len(k) == 1 and z[k[0] + 1][2] - z[k[0]][2] >= 430, [q[:2] for q in z])
    await m.move(x, 552); await a.wait(80); ok('H2 reverse to step 5', await pos() == -5); await m.move(x, ys[6] + 25); await a.wait(80); ok('H3 middle is Stop', await pos() == 0); await a.wait(500); await m.move(x, ys[10] + 25); await a.wait(80); ok('drives again', await pos() == 3)
    await a.js('window.T=now()'); await m.up(); await a.wait(100); ok('H4 release stops', await pos() == 0 and await aim() == 0); t = await a.js('log.find(e=>e[0]>T+31&&e[1][5]===0)[0]-T'); ok('H4 at once', t < 120, t)
    n = await a.js('log.length'); await m.move(x, ys[12]); await a.wait(700); ok('H4 stays stopped', await pos() == 0 and all(q[0] == 0 for q in await a.runs(n)))
    await m.move(x, ys[10]); await m.down(); await a.wait(80); ok('touching a mark drives there', await pos() == 3); await m.move(x, ys[2]); await a.wait(60); await m.up(); await a.wait(700); ok('H4 release also ends a waiting start', await pos() == 0 and await aim() == 0)
    for end in ('pointercancel', 'lostpointercapture'):
        await m.move(x, ys[9]); await m.down(); await a.wait(80); on = await pos(); await a.js(f"rail.dispatchEvent(new PointerEvent('{end}',{{pointerId:grip.pid}}))"); ok(f'H4 {end} stops', on == 2 and await pos() == 0); await m.up(); await a.wait(600)
    await m.move(x, ys[9]); await m.down(); await a.wait(80); await a.js("rail.dispatchEvent(new PointerEvent('pointerdown',{pointerId:77,clientY:%f}))" % ys[1]); ok('a second finger changes nothing', await pos() == 2); await a.js("rail.dispatchEvent(new PointerEvent('pointerup',{pointerId:77}))"); ok('nor does lifting it', await pos() == 2)
    await a.js("rail.dispatchEvent(new PointerEvent('pointerdown',{pointerId:78,isPrimary:true,clientY:%f}))" % ys[6]); ok('H4 a new touch recovers from a missed release', await pos() == 0 and await a.js('grip.pid') == 78); await a.js("rail.dispatchEvent(new PointerEvent('pointerup',{pointerId:78}))"); await m.up(); await a.wait(600)
    await pg.focus('#slider'); await pg.keyboard.down('ArrowUp'); await pg.keyboard.down('ArrowUp'); await a.wait(80); ok('Q4 arrow keys', await pos() == 1 and await pg.get_attribute('#slider', 'aria-valuetext') == 'Forward, step 1'); await pg.keyboard.up('ArrowUp'); ok('H4 releasing the key stops', await pos() == 0); await a.wait(600)
    await m.move(x, ys[8]); await m.down(); await a.wait(80); on = await pos(); await a.js("window.dispatchEvent(new Event('blur'))"); ok('H4 losing the screen stops', on == 1 and await pos() == 0); await m.move(x, ys[11]); await a.wait(700); ok('H4 finger still down does nothing', await pos() == 0); await m.up()
    await m.move(x, ys[10]); await m.down(); await a.wait(80); await a.js('lastTap=Date.now()-6*60e3'); await a.wait(400); ok('S6 idle stops and centres the knob', await pos() == 0 and await aim() == 0); await m.up(); await a.wait(600)
    await m.down(); await a.wait(80); await a.js("fail=true;dev.gatt.connected=false;dev.dispatchEvent(new Event('gattserverdisconnected'))"); await a.wait(100); ok('lost shows the red screen', await pg.is_visible('#lost'))
    await a.js('fail=false'); await a.wait(1500); ok('reconnect stays stopped', await pos() == 0 and await aim() == 0 and await pg.is_visible('#slider')); await m.up(); ok('no page errors, slider', not a.errs, a.errs)

async def sizes(b):
    for size in ((375, 553), (320, 480), (320, 553), (390, 700), (430, 800), (768, 900)):
        a = await App().open(b, size=size, steps='f3 w2 r2 f2s f1'); pg = a.pg; bad = await a.js(LAYOUT); await a.shot(f'size_{size[0]}x{size[1]}')
        await pg.tap('#go'); await a.wait(150); bad += await a.js(LAYOUT); await pg.tap('#pstop'); await pg.tap('#mode'); bad += await a.js(LAYOUT); await pg.context.close(); ok(f'fits {size[0]} x {size[1]}', not bad, bad)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for group in ((building, running, turning), (joining, ending, slider, buttons), (sizes,)): await asyncio.gather(*(t(b) for t in group))
        print('Screenshots in', OUT); await b.close()
if __name__ == '__main__': asyncio.run(main())
