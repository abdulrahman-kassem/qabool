import sys, asyncio
from playwright.sync_api import sync_playwright
BASE=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8765"
jobs=[("overview","#/overview"),("queue","#/queue"),("claim","#/claim/CLM-S-0001"),("check","#/check")]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for dev,vp,mob in (("d",{"width":1440,"height":900},False),("m",{"width":390,"height":844},True)):
        for lang in ("ar","en"):
            ctx=b.new_context(viewport=vp,is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1,locale="ar-EG" if lang=="ar" else "en-US")
            pg=ctx.new_page(); errs=[]
            pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("pageerror",lambda e: errs.append(str(e)))
            for name,h in jobs:
                pg.goto(BASE+"/"+h); pg.wait_for_timeout(1800)
                if name=="check":
                    pg.select_option("#ex","ex1"); pg.wait_for_timeout(1500)
                pg.screenshot(path=f"/tmp/qb/shots/{dev}-{lang}-{name}.png",full_page=(name!="check" or True))
                ov=pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
                if ov: errs.append("HORIZONTAL OVERFLOW on "+name)
            print(dev,lang,errs)
            ctx.close()
    b.close()
