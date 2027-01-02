"""Optional local UI checks using Playwright and installed Chromium."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from build import build, ROOT

with TemporaryDirectory() as tmp, sync_playwright() as driver:
    pagefile = Path(tmp)/"lab.html"
    pagefile.write_text(build(), encoding="utf-8")
    browser = driver.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width":390, "height":840})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: errors.append(r.url) if not r.url.startswith("file:") else None)
    page.goto(pagefile.as_uri())
    assert not errors, errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert "ενεργή" in page.inner_text("#records")
    page.locator("nav button").nth(2).click()
    assert "ιστορική" in page.inner_text("#records")
    with page.expect_download() as downloaded:
        page.click("#save")
    assert json.loads(downloaded.value.path().read_bytes())["state"]["successors"] == {"c":"d"}
    page.select_option("#pin","NOEMA-DISCOURSE/0.1")
    assert page.is_disabled("#save") and not page.text_content("#output")
    page.locator("nav button").first.click()
    page.fill("#wire","invalid")
    assert not page.text_content("#output")
    page.click("#run")
    assert page.is_disabled("#save")
    page.set_viewport_size({"width":1280,"height":920})
    page.locator("nav button").nth(1).click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    total = 0
    for p in json.loads((ROOT/"tools/local-acceptance-plan.json").read_bytes())["native_profiles"]:
        rows = json.loads((ROOT/p["vectors"]).read_bytes())["cases"]
        refs = {r["name"]:r for r in json.loads((ROOT/p.get("reference",p["vectors"])).read_bytes())["cases"]}
        actual = page.evaluate("""([profile,rows])=>rows.map(raw=>{
          try{return registry.get(profile)(raw)}catch{return null}
        })""", [p["profile"],[r["transcript"] for r in rows]])
        for row, item in zip(rows, actual, strict=True):
            ref = refs[row["name"]]
            expected = {k:ref[k] for k in ("normalized","state")} if ref["valid"] else None
            assert item == expected, row["name"]
            total += 1
    assert total == 251 and not errors, errors
    print("PASS", total, "decoder cases and UI controls")
    browser.close()
