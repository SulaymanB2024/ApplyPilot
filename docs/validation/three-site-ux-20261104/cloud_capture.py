#!/usr/bin/env python3
"""Finite public-URL UX capture on the admitted Linux Cloud browser; installs nothing.

UX_BROWSER_SLOT=cleared python3 docs/ui-audit-20261104/cloud_capture.py \
  --mode pair --deadline 2026-11-05T01:00:00Z \
  --assets-root /absolute/checkout/docs/ui-audit-20261104/assets \
  --output /absolute/checkout/docs/ui-audit-20261104/cloud-output --include-dev

The deadline is a hard UTC/offset timestamp, including 90 seconds for cleanup.
Candidate assets retain system/, guides/ and housing/ paths under --assets-root.
Only this owned worker/session may be terminated. This script never runs on macOS.
"""

import argparse
import asyncio
import base64
from datetime import datetime
import importlib.metadata
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import sys
import time
from urllib.parse import urlsplit


TECH = "https://sulayman-bowles.tech"
DEV = "https://sulayman-bowles.dev"
ASSETS = {
    "/system/system.css": "system/system.css",
    "/guides/ut-article-tools.mjs": "guides/ut-article-tools.mjs",
    "/guides/ut-articles.css": "guides/ut-articles.css",
    "/housing/decision.mjs": "housing/decision.mjs",
    "/housing/decision.css": "housing/decision.css",
}
ANALYTICS = re.compile(
    r"google-analytics|googletagmanager|doubleclick|googlesyndication|"
    r"posthog|segment\.(?:com|io)|mixpanel|plausible|vercel(?:-insights|analytics)|"
    r"(?:^|\.)linkedin\.com|facebook|fbcdn|clarity\.ms|hotjar|fullstory|rb2b|reb2b|sentry",
    re.I,
)
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 24 * 1024 * 1024
CLEANUP = 90
WORKLOAD = 360


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def arguments():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=("pair", "before", "candidate", "live"), default="pair")
    p.add_argument("--deadline", required=True, help="Absolute ISO timestamp with Z or UTC offset")
    p.add_argument("--output", required=True, type=Path, help="Fresh absolute owned output directory")
    p.add_argument("--assets-root", type=Path, default=Path(__file__).resolve().parent / "assets")
    p.add_argument("--include-dev", action="store_true", help="Add .dev baseline only; no .dev overrides")
    p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--work-end", type=float, help=argparse.SUPPRESS)
    return p.parse_args()


def deadline_timestamp(text):
    require(bool(re.search(r"T.*(?:Z|[+-]\d\d:\d\d)$", text)), "Deadline needs an explicit date, time and timezone")
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    require(value.tzinfo is not None, "Deadline must be timezone-aware")
    return value.timestamp()


def candidate_assets(args):
    if args.mode not in ("pair", "candidate"):
        return {}
    root = args.assets_root.resolve(strict=True)
    result = {}
    for public, relative in ASSETS.items():
        path = (root / relative).resolve(strict=True)
        require(path.is_relative_to(root) and path.is_file(), "Candidate asset escaped its root: " + relative)
        body = path.read_bytes()
        require(0 < len(body) <= MAX_FILE, "Unexpected candidate asset size: " + relative)
        result[public] = body
    return result


class Results:
    def __init__(self, output):
        self.output, self.lines, self.failed, self.incomplete = output, [], False, False

    def write(self, text):
        self.lines.append(text)
        print(text, flush=True)

    def check(self, mode, label, passed, detail="", required=True):
        status = "PASS" if passed else "FINDING" if mode == "before" else "FAIL" if required else "UNRELATED"
        if not passed and mode != "before" and required:
            self.failed = True
        self.write(f"{status} {mode}: {label}" + (" — " + str(detail).replace("\n", " ")[:600] if detail else ""))

    async def image(self, page, label, focus=None):
        require(bool(re.fullmatch(r"[a-z0-9-]+", label)), "Unsafe screenshot name")
        if focus is not None and await focus.count():
            await focus.first.scroll_into_view_if_needed(timeout=4000)
        await page.screenshot(path=str(self.output / (label + ".png")), full_page=False,
                              animations="disabled", caret="hide", timeout=12000)
        self.write("PNG " + label + ".png")

    def save(self):
        (self.output / "CAPTURE_SUMMARY.txt").write_text("\n".join(self.lines) + "\n", encoding="utf-8")


async def expand_for(locator):
    # Open real disclosure summaries; the eventual dialog trigger is a trusted click.
    for _ in range(5):
        closed = locator.locator("xpath=ancestor::details[not(@open)]")
        if not await closed.count():
            return
        await closed.first.locator("summary").first.click(timeout=4000)
    raise RuntimeError("Too many closed disclosure ancestors")


async def navigate(page, path, base=TECH):
    response = await page.goto(base + path, wait_until="domcontentloaded", timeout=20000)
    require(response is not None and response.status == 200, "HTML did not return 200: " + path)
    await page.evaluate("() => Promise.race([document.fonts.ready, new Promise(r=>setTimeout(r,1800))])")


async def gpa(page, mode, width, results):
    await navigate(page, "/research/texas/ut-austin-gpa-calculator")
    form = page.locator("[data-gpa-tool]")
    await page.wait_for_function("() => document.querySelectorAll('[data-gpa-courses] select').length === 3", timeout=8000)
    grades, credits = form.locator("[data-gpa-courses] select"), form.locator("[data-gpa-courses] input")
    state = ([await grades.nth(i).input_value() for i in range(3)], [await credits.nth(i).input_value() for i in range(3)])
    results.check(mode, "GPA example values", state == (["A", "B+", "B"], ["3", "3", "1"]), state)
    output = form.locator("[data-tool-result]")
    results.check(mode, "GPA example remains 3.570", "3.570" in await output.inner_text(), await output.inner_text())
    if mode != "before":
        results.check(mode, "GPA structured result", await output.locator(".ut-tool-metric").count() >= 1)
    await results.image(page, f"{mode}-{width}-gpa-example", output)
    for i, grade in enumerate(("A", "B+", "B")):
        await credits.nth(i).fill(("3", "3", "1")[i])
        await grades.nth(i).select_option(grade)
    await grades.first.select_option("")
    results.check(mode, "GPA invalid grade feedback", "Choose a grade for course 1" in await output.inner_text())
    await grades.first.select_option("A")
    results.check(mode, "GPA recovers from invalid input", "3.570" in await output.inner_text())
    await credits.first.fill("4")
    await form.locator('button[type="reset"]').click()
    reset = ([await grades.nth(i).input_value() for i in range(3)], [await credits.nth(i).input_value() for i in range(3)])
    results.check(mode, "GPA reset restores example", reset == (["A", "B+", "B"], ["3", "3", "1"]) and "3.570" in await output.inner_text())


async def budget(page, mode, width, results):
    await navigate(page, "/research/texas/ut-austin-cost-of-attendance")
    form = page.locator("[data-budget-tool]")
    for name in ("recurring", "upfront", "food", "deposit"):
        await form.locator(f'[name="{name}"]').fill("")
    for name, value in (("rent", "1200"), ("payments", "12"), ("fundingMonths", "12")):
        await form.locator(f'[name="{name}"]').fill(value)
    await form.locator('button[type="submit"]').click()
    output = form.locator("[data-tool-result]")
    text = await output.inner_text()
    results.check(mode, "Budget $14,400 / $1,200", "$14,400" in text and "$1,200" in text, text)
    results.check(mode, "Budget unknown costs and deposit remain explicit", all(x in text.lower() for x in ("fees per payment", "sign-up fees", "food", "deposit not entered")))
    if mode != "before":
        values = await output.locator(".ut-tool-metric strong").all_text_contents()
        results.check(mode, "Budget structured metrics", values == ["$14,400", "$1,200"], values)
        results.check(mode, "Result keeps phrasing markup inside status paragraph", await output.evaluate("el => el.tagName==='P' && !el.querySelector('div,dl,section,p') && el.getAttribute('role')==='status'"))
    await results.image(page, f"{mode}-{width}-budget-result", output)
    await form.locator('[name="payments"]').fill("0")
    results.check(mode, "Budget rejects zero payments", "1 to 60" in await output.inner_text())
    await form.locator('[name="payments"]').fill("12")
    results.check(mode, "Budget recovers", "$14,400" in await output.inner_text())


DECISION_PLAN = """async () => {
  const [{defaultScenario,money},{costItem,planKey},{loadLiveHousingData}] = await Promise.all([
    import('/housing/model.mjs'),import('/housing/decision-model.mjs'),import('/housing/live-observations.mjs')]);
  const raw=await (await fetch('/housing/data.json')).json();
  const data=await loadLiveHousingData(raw);
  const p=data.properties.find(p=>/castilian/i.test(p.id+' '+p.name));
  if(!p)throw Error('Castilian property is absent');
  const choices=p.plans.filter(q=>q.installments===10 && q.contractPrice==null && q.contractCalculationAllowed!==false &&
    (q.fixedTotal??q.baseRent)!=null && !q.requiresPriceConfirmation && !q.priceConflict && q.year!=='unconfirmed');
  choices.sort((a,b)=>String(b.year).localeCompare(String(a.year)));
  const q=choices[0];if(!q)throw Error('No qualified ten-payment Castilian plan');
  const {cost}=costItem({p,q,key:planKey(p,q)},defaultScenario,{});
  const expected=money(cost.contractKnown)+(cost.contractKnownHigh!=null&&Math.abs(cost.contractKnownHigh-cost.contractKnown)>.009?'–'+money(cost.contractKnownHigh):'');
  return {property:p.id,plan:q.id,name:q.name,year:q.year,basis:q.basis,monthly:q.monthlyComparable,
    expected,known:cost.contractKnown,payments:q.installments};
}"""


async def decision(page, mode, width, results):
    await navigate(page, "/housing/decision")
    await page.wait_for_function("() => document.querySelector('#decision-property')?.options.length>1 && !document.querySelector('#decision-tools')?.hidden", timeout=12000)
    model = await page.evaluate(DECISION_PLAN)
    require(model["known"] is not None, "Qualified Castilian model subtotal is absent")
    prop, plan = page.locator("#decision-property"), page.locator("#decision-plan")
    await expand_for(prop)
    await prop.select_option(model["property"])
    await plan.select_option(model["plan"])
    selected = await plan.locator("option:checked").inner_text()
    if mode != "before":
        results.check(mode, "Concise plan option", len(selected) <= max(100, len(model["name"]) + 58) and not re.search(r"count and frequency|per installment;|frequency.*unverified", selected, re.I), selected)
        details = page.locator("#decision-plan-details")
        text = await details.inner_text() if await details.count() else ""
        results.check(mode, "Full selected terms stay beside the picker", model["name"] in text and model["basis"] in text and "decision-plan-details" in (await plan.get_attribute("aria-describedby") or ""), text)
    results.check(mode, "Both plan fields retain required validation", await prop.get_attribute("required") is not None and await plan.get_attribute("required") is not None)
    await page.locator("#decision-add-button").click()
    await page.locator(".decision-cost-table").wait_for(state="visible", timeout=6000)
    rows = page.locator(".decision-cost-table tbody tr")
    known = rows.filter(has=page.locator("th", has_text=re.compile(r"^Known lease payments$")))
    actual = await known.locator("td strong").first.inner_text() if await known.count() else "row absent"
    results.check(mode, "Model-derived ten-payment lease subtotal", actual == model["expected"], f"{model['payments']} payments; expected {model['expected']}; UI {actual}")
    monthly = rows.filter(has=page.locator("th", has_text=re.compile(r"^Monthly budget$")))
    monthly_text = await monthly.locator("td").first.inner_text() if await monthly.count() else "row absent"
    results.check(mode, "Academic installments do not become monthly rent", model["monthly"] is False and "Not a monthly rate" in monthly_text, monthly_text)
    results.check(mode, "Private budget inputs stay out of shared URL", not re.search(r"[?&](?:recurring|credit|utilities|insurance|fundingMonths)=", page.url))
    await results.image(page, f"{mode}-{width}-decision-costs", known if await known.count() else page.locator("#decision-costs"))


FOCUS_STYLE = """() => {
  const el=document.activeElement,s=getComputedStyle(el),r=el.getBoundingClientRect();
  const rgb=x=>(x.match(/[\\d.]+/g)||[]).map(Number);
  const lum=c=>c.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
  const a=lum(rgb(s.color)),b=lum(rgb(s.backgroundColor));
  return {skip:el.matches('a.skip,a.skip-link'),contrast:(Math.max(a,b)+.05)/(Math.min(a,b)+.05),
    visible:r.width>0&&r.height>0&&r.top>=0&&r.bottom<=innerHeight,
    header:!!el.closest('.gw-masthead,.housing-header,header'),
    ring:(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||s.boxShadow!=='none',
    label:(el.innerText||el.getAttribute('aria-label')||'').slice(0,80),trusted:window.__uxKey?.trusted};
}"""


async def escape_dialog(page, dialog_id, trigger, mode, results):
    await expand_for(trigger)
    await trigger.click(timeout=5000)
    dialog = page.locator("#" + dialog_id)
    await dialog.wait_for(state="visible", timeout=6000)
    await page.keyboard.press("Escape")
    try:
        await page.wait_for_function("id => !document.getElementById(id).open", arg=dialog_id, timeout=1500)
    except Exception:
        pass
    closed = await dialog.get_attribute("open") is None
    returned = await trigger.evaluate("el => el===document.activeElement")
    key = await page.evaluate("() => window.__uxKey")
    results.check(mode, dialog_id + " trusted Escape + focus return", closed and returned and bool(key and key["trusted"] and key["key"] == "Escape"))
    if not closed:
        await dialog.locator('[data-action="close-dialog"]').click(timeout=3000)


async def housing(page, mode, width, results):
    await navigate(page, "/housing")
    await page.wait_for_function("() => document.querySelector('#results input[data-compare]')", timeout=12000)
    await page.keyboard.press("Tab")
    style = await page.evaluate(FOCUS_STYLE)
    results.check(mode, "Trusted Tab reveals legible skip link", style["skip"] and style["trusted"] and style["visible"] and style["contrast"] >= 4.5, style)
    await results.image(page, f"{mode}-{width}-skip-focus")
    for _ in range(12):
        await page.keyboard.press("Tab")
        style = await page.evaluate(FOCUS_STYLE)
        if style["header"]:
            break
    results.check(mode, "Header focus indicator", style["header"] and style["ring"] and style["trusted"], style, required=False)
    await escape_dialog(page, "quote-dialog", page.locator('[data-action="worksheet"]').first, mode, results)
    await escape_dialog(page, "budget-dialog", page.locator('[data-action="assumptions"]').first, mode, results)
    for index in (0, 1):
        await page.locator('#results input[data-compare]').nth(index).check(timeout=5000)
    await escape_dialog(page, "compare-dialog", page.locator('[data-action="compare"]').first, mode, results)
    walk = await page.locator("#results").inner_text()
    results.check(mode, "Directory exposes walk estimates", bool(re.search(r"\d+.*?min walk", walk, re.I)))
    if width == 390:
        more = page.locator('button[data-action="more-filters"]')
        if await more.count() and await more.first.is_visible() and await more.first.get_attribute("aria-expanded") != "true":
            await more.first.click()
        targets = await page.evaluate("""() => {
          const visible=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'};
          const controls=[...document.querySelectorAll('#filters input:not([type=checkbox]),#filters select,.mobile-filters-toggle')].filter(visible);
          const boxes=controls.map(e=>{const r=e.getBoundingClientRect();return {name:e.name||e.id||'more filters',height:r.height,width:r.width}});
          const labels=[...document.querySelectorAll('#filters input[type=checkbox]')].map(e=>({e,label:e.labels?.[0]})).filter(x=>x.label&&visible(x.label)).map(({e,label})=>{const r=label.getBoundingClientRect();return {name:e.id,height:r.height,width:r.width}});
          return {small:boxes.concat(labels).filter(r=>r.height<44||r.width<44),controls:boxes.length,labels:labels.length};
        }""")
        results.check(mode, "Phone primary controls and checkbox label hitboxes", not targets["small"] and targets["controls"] > 0 and targets["labels"] > 0, targets, required=False)


async def mobile_menu(page, mode, width, results):
    await navigate(page, "/housing/map")
    menu = page.locator("details.gw-mobile-menu").first
    require(await menu.count() > 0, "Shared menu selector changed")
    if await menu.get_attribute("open") is not None:
        await menu.locator("summary").click()
    hits = """el => [...el.querySelectorAll('.gw-menu-panel a')].some(a=>{const r=a.getBoundingClientRect();if(r.width<=0||r.height<=0)return false;const x=Math.max(0,Math.min(innerWidth-1,r.x+r.width/2)),y=r.y+r.height/2;if(y<0||y>=innerHeight)return false;return !!document.elementFromPoint(x,y)?.closest('.gw-menu-panel')})"""
    results.check(mode, "Closed menu does not intercept map hits", not await menu.evaluate(hits), required=False)
    summary = menu.locator("summary")
    if width == 390 and await summary.is_visible():
        await summary.click()
        results.check(mode, "Open phone menu has real link hit targets", await menu.evaluate(hits), required=False)
        await results.image(page, f"{mode}-{width}-map-menu-open")
        await summary.click()
        results.check(mode, "Menu close releases hit targets", not await menu.evaluate(hits), required=False)


async def courses(page, mode, width, results):
    await navigate(page, "/courses")
    await page.locator("#class-query").fill("ZZZ UX AUDIT 99999")
    status = page.locator("#class-status")
    try:
        await page.wait_for_function("() => /No classes/i.test(document.querySelector('#class-status')?.textContent||'')", timeout=5000)
    except Exception:
        pass
    text = await status.inner_text() if await status.count() else "status missing"
    announced = await status.count() > 0 and await status.get_attribute("role") == "status" and await status.get_attribute("aria-live") == "polite" and bool(re.search(r"No classes", text, re.I))
    results.check(mode, "Course nonsense query announces no results", announced, text)
    await results.image(page, f"{mode}-{width}-course-empty", status if await status.count() else page.locator("#class-query"))


async def tower(page, mode, width, results):
    await navigate(page, "/tower")
    load = page.locator(".world-load-button")
    if await load.count() and await load.is_visible():
        await load.click(timeout=4000)
    hydrated = False
    try:
        await page.wait_for_function("() => document.documentElement.dataset.renderer!=='deferred' && !document.documentElement.classList.contains('scene-dormant')", timeout=8000)
        toggle = page.locator(".activity-toggle").first
        old = await toggle.get_attribute("aria-pressed")
        if await toggle.is_visible():
            await toggle.click(timeout=3000)
            await page.wait_for_function("old => document.querySelector('.activity-toggle')?.getAttribute('aria-pressed')!==old", arg=old, timeout=3000)
            hydrated = True
    except Exception:
        pass
    text = await page.locator("#experience-description").inner_text()
    results.check(mode, "Tower description after runtime hydration", hydrated and "river city" not in text.lower() and bool(re.search(r"tower|ut austin", text, re.I)), f"hydrated={hydrated}; {text}", required=False)
    await results.image(page, f"{mode}-{width}-tower-runtime")


async def dev_baseline(page, width, results):
    await navigate(page, "/work", DEV)
    header = page.locator(".personal-header")
    await header.wait_for(state="visible", timeout=8000)
    await results.image(page, f"dev-before-{width}-work-light")
    toggle = page.get_by_role("button", name=re.compile(r"switch to dark mode", re.I))
    if not await toggle.count():
        toggle = page.locator('[aria-label*="dark" i], [title*="dark" i], .appearance-toggle').first
    require(await toggle.count() > 0, "Appearance toggle selector changed")
    await toggle.click(timeout=4000)
    await page.wait_for_function("() => document.documentElement.dataset.appearance==='dark'", timeout=4000)
    contrast = await header.locator("nav a").first.evaluate("""el => {
      const rgb=s=>(s.match(/[\\d.]+/g)||[]).slice(0,3).map(Number);
      const lum=a=>a.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
      let p=el,bg;while(p){bg=getComputedStyle(p).backgroundColor;if(!/rgba\\([^)]*,\\s*0\\)/.test(bg)&&bg!=='transparent')break;p=p.parentElement}
      const a=lum(rgb(getComputedStyle(el).color)),b=lum(rgb(bg));return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    }""")
    results.check("before", f".dev {width} dark header contrast", contrast >= 4.5, f"{contrast:.2f}:1")
    await results.image(page, f"dev-before-{width}-work-dark")
    about = header.get_by_role("link", name=re.compile(r"^about$", re.I)).first
    if not await about.count() or not await about.is_visible():
        menu = header.get_by_role("button", name=re.compile(r"menu", re.I)).first
        if await menu.count() and await menu.is_visible():
            await menu.click(timeout=4000)
            about = header.get_by_role("link", name=re.compile(r"^about$", re.I)).first
    await expand_for(about)
    await about.click(timeout=4000)
    try:
        await page.wait_for_function("() => /about/i.test(document.title)", timeout=5000)
    except Exception:
        pass
    path = urlsplit(page.url)
    results.check("before", f".dev {width} clean client route", path.path.rstrip("/") == "/about" and not path.fragment.startswith("/"), path.path + ("#" + path.fragment if path.fragment else ""))
    results.check("before", f".dev {width} route title updates", "about" in (await page.title()).lower(), await page.title())
    await page.go_back(wait_until="domcontentloaded", timeout=12000)
    results.check("before", f".dev {width} Back returns to work", urlsplit(page.url).path.rstrip("/") == "/work")


async def capture(args, assets, results):
    from playwright.async_api import async_playwright

    browser = playwright = None
    contexts = []
    overrides = set()
    blocked = {"writes": 0, "analytics": 0, "feed": 0}
    modes = ("before", "candidate") if args.mode == "pair" else (args.mode,)
    task = asyncio.current_task()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, task.cancel)
    try:
        async with asyncio.timeout(max(0.1, args.work_end - time.time())):
            playwright = await async_playwright().start()
            browser = await playwright.chromium.launch(executable_path=playwright.chromium.executable_path,
                headless=True, timeout=25000, args=["--use-mock-keychain", "--password-store=basic"])
            results.write(f"Browser Chromium {browser.version}; strict TLS; isolated contexts; no installs")
            for mode in modes:
                for width, height in ((390, 844), (1440, 900)):
                    context = await browser.new_context(viewport={"width": width, "height": height},
                        device_scale_factor=1, is_mobile=width == 390, has_touch=width == 390,
                        reduced_motion="reduce", service_workers="block", ignore_https_errors=False,
                        color_scheme="light")
                    contexts.append(context)
                    context.set_default_timeout(5000)
                    await context.add_init_script("document.addEventListener('keydown',e=>{window.__uxKey={key:e.key,trusted:e.isTrusted}},true)")

                    async def read_only(route):
                        current_mode = mode
                        request = route.request
                        parsed = urlsplit(request.url)
                        if request.method not in ("GET", "HEAD"):
                            blocked["writes"] += 1
                            await route.abort("blockedbyclient")
                        elif ANALYTICS.search(parsed.hostname or "") or re.search(r"(?:^|/)(?:analytics\.js|collect|track)(?:/|$)|/_vercel/(?:insights|speed-insights)", parsed.path):
                            blocked["analytics"] += 1
                            await route.abort("blockedbyclient")
                        elif parsed.hostname in ("sulayman-bowles.tech", "www.sulayman-bowles.tech") and parsed.path == "/housing/live.json" and current_mode != "live":
                            blocked["feed"] += 1
                            await route.fulfill(status=503, content_type="application/json", body='{"error":"static UX comparison"}', headers={"cache-control": "no-store"})
                        elif current_mode == "candidate" and parsed.hostname in ("sulayman-bowles.tech", "www.sulayman-bowles.tech") and parsed.path in assets:
                            overrides.add(parsed.path)
                            await route.fulfill(status=200, body=assets[parsed.path], content_type="text/css; charset=utf-8" if parsed.path.endswith(".css") else "text/javascript; charset=utf-8", headers={"cache-control": "no-store"})
                        else:
                            await route.continue_()

                    await context.route("**/*", read_only)
                    if hasattr(context, "route_web_socket"):
                        await context.route_web_socket("**/*", lambda socket: socket.close(code=1008, reason="read-only UX capture"))
                    try:
                        for name, operation in (("gpa", gpa), ("budget", budget), ("decision", decision), ("housing", housing), ("mobile-menu", mobile_menu), ("courses", courses), ("tower", tower)):
                            page = await context.new_page()
                            errors = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            try:
                                await operation(page, mode, width, results)
                            except asyncio.CancelledError:
                                raise
                            except Exception as error:
                                results.incomplete = True
                                results.write(f"INCOMPLETE {mode}-{width}-{name}: {type(error).__name__}: {str(error)[:450]}")
                            finally:
                                if errors:
                                    results.write(f"UNRELATED {mode}-{width}-{name} runtime: " + " | ".join(errors[:2])[:600])
                                await page.close()
                    finally:
                        await context.close()
                        contexts.remove(context)
            if "candidate" in modes:
                results.check("candidate", "Exactly five intended candidate assets exercised", overrides == set(ASSETS), ", ".join(sorted(overrides)))
            if args.include_dev:
                for width, height in ((390, 844), (1440, 900)):
                    context = await browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1,
                        is_mobile=width == 390, has_touch=width == 390, reduced_motion="reduce",
                        service_workers="block", ignore_https_errors=False, color_scheme="light")
                    contexts.append(context)
                    context.set_default_timeout(5000)
                    await context.route("**/*", read_only)
                    try:
                        page = await context.new_page()
                        try:
                            await dev_baseline(page, width, results)
                        except asyncio.CancelledError:
                            raise
                        except Exception as error:
                            results.incomplete = True
                            results.write(f"INCOMPLETE dev-before-{width}: {type(error).__name__}: {str(error)[:450]}")
                        finally:
                            await page.close()
                    finally:
                        await context.close()
                        contexts.remove(context)
    except (TimeoutError, asyncio.CancelledError):
        results.incomplete = True
        results.write("INCOMPLETE: workload deadline or termination reached; entering owned cleanup")
    finally:
        clean = True
        for context in contexts:
            try:
                await asyncio.wait_for(context.close(), timeout=5)
            except Exception:
                clean = False
        if browser is not None:
            try:
                await asyncio.wait_for(browser.close(), timeout=12)
            except Exception:
                clean = False
        if playwright is not None:
            try:
                await asyncio.wait_for(playwright.stop(), timeout=10)
            except Exception:
                clean = False
        results.incomplete |= not clean
        results.write("Cleanup " + ("PASS" if clean else "INCOMPLETE") + "; blocked non-GET/HEAD=" + str(blocked["writes"]) + ", analytics=" + str(blocked["analytics"]) + ", frozen feeds=" + str(blocked["feed"]))
        results.save()


def export_images(output):
    images = sorted(output.glob("*.png"))
    encoded = [(path, base64.b64encode(path.read_bytes()) + b"\n") for path in images]
    problems = [f"{path.name}: base64 {len(data)} bytes exceeds 2 MiB" for path, data in encoded if len(data) > MAX_FILE]
    total = sum(len(data) for _, data in encoded)
    if not images:
        problems.append("No screenshots were captured")
    if total > MAX_TOTAL:
        problems.append(f"All per-image exports need {total} bytes, exceeding 24 MiB")
    if problems:
        # Do not resize, recompress, or select a subset to make an incomplete set look complete.
        text = "INCOMPLETE native PNG export; all captured originals remain in this directory.\n" + "\n".join(problems) + "\n"
        (output / "INCOMPLETE.txt").write_text(text, encoding="utf-8")
        print(text, flush=True)
        return False
    for path, data in encoded:
        target = path.with_suffix(".png.b64")
        target.write_bytes(data)
        print(f"EXPORT {target.name}: {len(data)} bytes", flush=True)
    print(f"EXPORT COMPLETE: {len(images)} original PNGs, {total} base64 bytes; no resizing or recompression", flush=True)
    return True


def main():
    args = arguments()
    require(os.environ.get("UX_BROWSER_SLOT") == "cleared", "UX_BROWSER_SLOT=cleared is required")
    require(platform.system() == "Linux", "Only the admitted Linux Cloud browser may run this harness; no Mac launch")
    require(importlib.metadata.version("playwright") == "1.64.1", "Use preinstalled Python Playwright 1.64.1; installs forbidden")
    require(args.output.is_absolute(), "--output must be absolute")
    hard_end = deadline_timestamp(args.deadline)
    assets = candidate_assets(args)
    if args.worker:
        require(args.work_end is not None and time.time() < args.work_end <= hard_end - CLEANUP and args.work_end - time.time() <= WORKLOAD,
                "Worker needs a live supervisor deadline capped at six minutes with 90 seconds cleanup")
        results = Results(args.output)
        try:
            asyncio.run(capture(args, assets, results))
        except Exception as error:
            results.incomplete = True
            results.write(f"INCOMPLETE worker: {type(error).__name__}: {str(error)[:450]}")
            results.save()
        return 2 if results.incomplete else 1 if results.failed else 0
    start = time.time()
    work_end = min(start + WORKLOAD, hard_end - CLEANUP)
    require(work_end - start >= 30, "Deadline must leave at least 30 seconds of workload plus 90 seconds cleanup")
    require(not args.output.exists(), "Use a fresh output directory; existing data will not be overwritten")
    args.output.mkdir(parents=True)
    command = [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--worker", "--work-end", str(work_end)]
    process = subprocess.Popen(command, start_new_session=True)
    status = 2
    try:
        try:
            status = process.wait(timeout=max(1, work_end - time.time()) + 30)
        except subprocess.TimeoutExpired:
            print("INCOMPLETE: owned worker exceeded workload/normal cleanup allowance", flush=True)
    finally:
        # This session was created exclusively for this worker and its browser.
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)
    if not (args.output / "CAPTURE_SUMMARY.txt").is_file():
        (args.output / "INCOMPLETE.txt").write_text("INCOMPLETE: worker did not finish its summary; no browser acceptance claim.\n", encoding="utf-8")
        status = 2
    if not export_images(args.output):
        status = 2
    print(f"FINISHED worker_exit={status}; output={args.output}", flush=True)
    return status


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, FileNotFoundError, importlib.metadata.PackageNotFoundError) as error:
        print("REFUSED: " + str(error), file=sys.stderr)
        sys.exit(2)
