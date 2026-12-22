import asyncio, os, pathlib, math, threading, functools, http.server, socketserver, json
from playwright.async_api import async_playwright
from PIL import Image

CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
LIBS = "/workspace/.cache/chromelibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/chromelibs/lib/x86_64-linux-gnu"
ENV = dict(os.environ, LD_LIBRARY_PATH=LIBS)

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "screens"
OUT.mkdir(exist_ok=True)
PAPER = (255, 255, 255)

# 이 사이트의 견적 폼 채우기 예시
FILL = {
    "chips": [("space", "주방·싱크대"), ("region", "검단·인천")],
    "texts": [("#f-place", "김포시 구래동"), ("#f-size", "24평"), ("#f-mat", "포그그레이 무광"), ("#f-when", "다음 달"), ("#f-memo", "냉장고장 같이"), ("#f-tel", "010-1234-5678")],
}


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    class Q(socketserver.TCPServer):
        allow_reuse_address = True
    httpd = Q(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def three_col(src, out, col_w, gap, bg=PAPER):
    im = Image.open(src).convert("RGB")
    scale = col_w / im.width
    h = round(im.height * scale)
    im = im.resize((col_w, h), Image.LANCZOS)
    col_h = math.ceil(h / 3)
    canvas = Image.new("RGB", (col_w * 3 + gap * 2, col_h), bg)
    for i in range(3):
        top = i * col_h
        bottom = min(top + col_h, h)
        if bottom > top:
            canvas.paste(im.crop((0, top, col_w, bottom)), (i * (col_w + gap), 0))
    canvas.save(out)


async def main():
    httpd, port = serve()
    URL = f"http://127.0.0.1:{port}/index.html"
    external = []
    console_errors = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, env=ENV, args=["--no-sandbox"])

        for w in [320, 360, 390, 430, 768, 900, 1024, 1280]:
            ctx = await browser.new_context(viewport={"width": w, "height": 860})
            page = await ctx.new_page()
            await page.goto(URL, wait_until="networkidle")
            sw = await page.evaluate("document.documentElement.scrollWidth")
            iw = await page.evaluate("window.innerWidth")
            print(f"overflow {w}px: scrollWidth={sw} innerWidth={iw} {'OK' if sw <= iw else 'FAIL'}")
            await ctx.close()

        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = await ctx.new_page()
        page.on("request", lambda r: external.append(r.url) if not (r.url.startswith(f"http://127.0.0.1:{port}") or r.url.startswith("data:")) else None)
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        await page.goto(URL, wait_until="networkidle")
        await page.wait_for_timeout(500)
        fold = await page.evaluate("""() => {
          const r = s => { const e = document.querySelector(s); if(!e) return null; const b = e.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
          const h1 = document.querySelector('.hero h1'); const cs = getComputedStyle(h1);
          return {
            vw: innerWidth, vh: innerHeight,
            h1lines: Math.round(h1.getBoundingClientRect().height / parseFloat(cs.lineHeight)),
            label: r('.hero-label'), lead: r('.hero-lead'), cta1: r('.hero-acts .btn-primary'), cta2: r('.hero-acts .btn-kakao'), photo: r('.hero-photo img')
          };
        }""")
        print("above-fold mobile:", json.dumps(fold, ensure_ascii=False))
        ok = fold["h1lines"] == 2 and fold["lead"]["bottom"] <= fold["vh"] and fold["cta1"]["bottom"] <= fold["vh"] and fold["cta2"]["bottom"] <= fold["vh"] and fold["photo"]["bottom"] <= fold["vh"]
        print("above-fold mobile OK" if ok else "above-fold mobile FAIL")
        await page.screenshot(path=str(OUT / "mobile-top.png"))
        fonts = await page.evaluate("Array.from(document.fonts).filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight)")
        print("fonts loaded:", json.dumps(sorted(set(fonts)), ensure_ascii=False))
        await ctx.close()

        ctx1 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
        page1 = await ctx1.new_page()
        await page1.goto(URL, wait_until="networkidle")
        await page1.evaluate("document.querySelectorAll('img').forEach(i=>{i.loading='eager';})")
        await page1.wait_for_function("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
        await page1.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page1.wait_for_timeout(600)
        await page1.evaluate("window.scrollTo(0, 0)")
        await page1.wait_for_timeout(300)
        await page1.add_style_tag(content=".mbar{display:none!important}")
        await page1.screenshot(path=str(OUT / "mobile-full.png"), full_page=True)
        await ctx1.close()

        ctx3 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page3 = await ctx3.new_page()
        await page3.goto(URL, wait_until="networkidle")
        await page3.locator("#quote").scroll_into_view_if_needed()
        await page3.wait_for_timeout(300)
        await page3.screenshot(path=str(OUT / "mobile-form.png"))
        await page3.locator(".btn-submit").click()
        await page3.wait_for_timeout(200)
        errs = await page3.evaluate("Array.from(document.querySelectorAll('.err')).filter(e=>!e.hidden).map(e=>e.textContent)")
        print("empty-submit errors:", json.dumps(errs, ensure_ascii=False))
        await page3.screenshot(path=str(OUT / "mobile-form-errors.png"))
        for name, value in FILL["chips"]:
            await page3.locator(f"label.chip:has(input[name='{name}'][value='{value}'])").click()
        for sel, value in FILL["texts"]:
            await page3.fill(sel, value)
        print("preview:\n" + await page3.inner_text("#pv"))
        await page3.screenshot(path=str(OUT / "mobile-form-filled.png"))
        await page3.locator(".btn-submit").click()
        await page3.wait_for_timeout(300)
        print("modal visible:", await page3.is_visible(".dlg"))
        print("summary:\n" + await page3.inner_text("#dlgSum"))
        print("sms href head:", (await page3.get_attribute("#dlgSms", "href"))[:90])
        await page3.screenshot(path=str(OUT / "mobile-modal.png"))
        await page3.locator("#dlgCopy").click()
        await page3.wait_for_timeout(200)
        print("note after copy:", await page3.inner_text("#dlgNote"))
        await page3.locator("#dlgClose").click()
        await ctx3.close()

        ctx2 = await browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        page2 = await ctx2.new_page()
        page2.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        await page2.goto(URL, wait_until="networkidle")
        await page2.wait_for_timeout(400)
        fold2 = await page2.evaluate("""() => {
          const r = s => { const e = document.querySelector(s); if(!e) return null; const b = e.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom)}; };
          const h1 = document.querySelector('.hero h1'); const cs = getComputedStyle(h1);
          return {
            vw: innerWidth, vh: innerHeight,
            h1lines: Math.round(h1.getBoundingClientRect().height / parseFloat(cs.lineHeight)),
            label: r('.hero-label'), lead: r('.hero-lead'), cta1: r('.hero-acts .btn-primary'), cta2: r('.hero-acts .btn-kakao'), photo: r('.hero-photo img')
          };
        }""")
        print("above-fold desktop:", json.dumps(fold2, ensure_ascii=False))
        ok2 = fold2["h1lines"] == 2 and fold2["lead"]["bottom"] <= fold2["vh"] and fold2["cta1"]["bottom"] <= fold2["vh"] and fold2["cta2"]["bottom"] <= fold2["vh"] and fold2["photo"]["bottom"] <= fold2["vh"]
        print("above-fold desktop OK" if ok2 else "above-fold desktop FAIL")
        await page2.screenshot(path=str(OUT / "desktop-top.png"))
        await page2.evaluate("document.querySelectorAll('img').forEach(i=>{i.loading='eager';})")
        await page2.wait_for_function("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
        await page2.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page2.wait_for_timeout(600)
        await page2.evaluate("window.scrollTo(0, 0)")
        await page2.wait_for_timeout(300)
        await page2.screenshot(path=str(OUT / "desktop-full.png"), full_page=True)
        await page2.locator("#quote").scroll_into_view_if_needed()
        await page2.wait_for_timeout(200)
        await page2.screenshot(path=str(OUT / "desktop-quote.png"))
        await ctx2.close()
        await browser.close()

    three_col(OUT / "mobile-full.png", OUT / "preview-mobile-3col.png", col_w=260, gap=12)
    three_col(OUT / "desktop-full.png", OUT / "preview-desktop-3col.png", col_w=512, gap=0)
    for name in ["mobile-top.png", "mobile-full.png", "desktop-top.png", "desktop-full.png", "mobile-modal.png", "preview-mobile-3col.png", "preview-desktop-3col.png"]:
        p = OUT / name
        if p.exists():
            w, h = Image.open(p).size
            print(f"{name}: {w}x{h}")
    print("external requests:", external)
    print("console errors:", console_errors)
    httpd.shutdown()

asyncio.run(main())
