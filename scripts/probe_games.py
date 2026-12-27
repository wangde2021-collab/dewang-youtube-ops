import asyncio, json
from playwright.async_api import async_playwright

GAMES = {
 "mole": "http://127.0.0.1:8911/games/mole.html",
 "frog": "http://127.0.0.1:8911/games/frog.html",
 "pacman": "http://127.0.0.1:8911/games/pacman.html",
 "zuma": "http://127.0.0.1:8911/games/zuma.html",
 "snake": "http://127.0.0.1:8911/games/snake.html",
}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox","--disable-dev-shm-usage"])
        for name, url in GAMES.items():
            ctx = await b.new_context(viewport={"width":540,"height":960}, device_scale_factor=2, record_video_dir="/workspace/youtube-ops/raw/probe", record_video_size={"width":540,"height":960}, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            errs=[]
            pg.on("console", lambda m, e=errs: e.append(m.text) if m.type=="error" else None)
            try:
                await pg.goto(url, wait_until="networkidle", timeout=20000)
                await pg.wait_for_timeout(2500)
                await pg.screenshot(path=f"/workspace/youtube-ops/raw/probe_{name}_start.png")
                # tap center + some random taps to start/play
                for (x,y) in [(270,480),(270,600),(270,700),(200,500),(340,500),(270,400)]:
                    try: await pg.touchscreen.tap(x,y)
                    except Exception: pass
                    await pg.wait_for_timeout(700)
                await pg.screenshot(path=f"/workspace/youtube-ops/raw/probe_{name}_play.png")
                txt = (await pg.inner_text("body"))[:400].replace("\n"," | ")
            except Exception as ex:
                txt = f"ERR {ex}"; errs.append(str(ex))
            print(f"== {name} ==\nTITLE: {await pg.title()}\nTEXT: {txt}\nERRORS: {errs[:3]}")
            await ctx.close()
        await b.close()
asyncio.run(main())
