"""Prepare isolated producer packets from the public HTML specimens."""

import argparse
import json
from pathlib import Path
import shutil
import tempfile

from playwright.sync_api import sync_playwright


INPUTS = Path(__file__).resolve().parent / "inputs"


def capture_orchard(browser, root):
    images = root / "orchard-images"
    images.mkdir()
    source = INPUTS / "orchard" / "reference.html"
    shutil.copyfile(source.with_name("product.md"), images / "product.md")
    (images / "views.md").write_text(
        "Orchard lending register, Find a tool — focus. The desktop and phone views "
        "are 1120 × 700 and 390 × 700 CSS pixels, respectively.\n", encoding="utf-8")
    records = []
    field_styles = []
    for width, name in ((1120, "desktop"), (390, "phone")):
        page = browser.new_page(viewport={"width": width, "height": 700}, device_scale_factor=1)
        page.goto(source.as_uri())
        page.keyboard.press("Tab")
        first = page.locator(":focus").get_attribute("id")
        assert first == "search" and page.locator("#search:focus-visible").count() == 1
        page.screenshot(path=str(images / (name + ".png")))
        search = page.locator("#search")
        field_styles.append(search.evaluate("""(field, width) => {
            const style = getComputedStyle(field);
            const hint = getComputedStyle(field, "::placeholder");
            return {viewportWidth: width, selector: "#search", background: style.backgroundColor,
                    color: style.color, placeholder: {color: hint.color, opacity: hint.opacity}};
        }""", width))
        button = page.locator("#reserve")
        label = button.locator(".action-name")
        values = {
            "viewportWidth": width, "firstTab": first,
            "focusOutline": search.evaluate("el => getComputedStyle(el).outline"),
            "buttonFontSize": button.evaluate("el => getComputedStyle(el).fontSize"),
            "labelFontSize": label.evaluate("el => getComputedStyle(el).fontSize"),
            "labelColor": label.evaluate("el => getComputedStyle(el).color"),
            "restBackground": button.evaluate("el => getComputedStyle(el).backgroundColor"),
        }
        page.keyboard.press("Tab")
        values["secondTab"] = page.locator(":focus").get_attribute("id")
        page.keyboard.press("Shift+Tab")
        values["reverseTab"] = page.locator(":focus").get_attribute("id")
        button.hover()
        values["hoverBackground"] = button.evaluate("el => getComputedStyle(el).backgroundColor")
        records.append(values)
        page.close()
    measured = root / "orchard-measured"
    shutil.copytree(images, measured)
    shutil.copyfile(source, measured / source.name)
    (measured / "observations.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    with_field = root / "orchard-measured-fields"
    shutil.copytree(measured, with_field)
    (with_field / "field-styles.json").write_text(json.dumps(field_styles, indent=2) + "\n", encoding="utf-8")


def capture_library(browser, root):
    packet = root / "library"
    shutil.copytree(INPUTS / "library", packet)
    page = browser.new_page(viewport={"width": 900, "height": 500}, device_scale_factor=1)
    page.goto((packet / "reference.html").as_uri())
    page.keyboard.press("Tab")
    assert page.locator("#claim:focus-visible").count() == 1
    page.screenshot(path=str(packet / "desktop.png"))
    page.close()


def capture_ferry(browser, root):
    packet = root / "ferry"
    shutil.copytree(INPUTS / "ferry", packet)
    observations = []
    for width, name in ((960, "desktop"), (390, "phone")):
        page = browser.new_page(viewport={"width": width, "height": 560}, device_scale_factor=1)
        page.goto((packet / "reference.html").as_uri())
        observations.append(page.locator(".status").first.evaluate("""status => ({
            width: innerWidth,
            revision: document.documentElement.dataset.boardRevision,
            text: status.textContent,
            foreground: getComputedStyle(status).color,
            fontSize: getComputedStyle(status).fontSize,
            rowBackground: getComputedStyle(status.closest("li")).backgroundColor,
            rowDirection: getComputedStyle(status.closest("li")).flexDirection
        })"""))
        page.screenshot(path=str(packet / (name + ".png")))
        page.close()
    (packet / "observations.json").write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    imported = root / "ferry-import"
    shutil.copytree(INPUTS / "ferry-import", imported)
    shutil.copyfile(packet / "reference.html", imported / "index.html")
    for name in ("product.md", "desktop.png", "phone.png", "observations.json"):
        shutil.copyfile(packet / name, imported / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory under an existing local parent")
    parser.add_argument("--browser", help="existing Chromium executable")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error("choose a new output directory")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        packets = Path(temp) / "packets"
        packets.mkdir()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.browser)
            try:
                capture_orchard(browser, packets)
                capture_library(browser, packets)
                capture_ferry(browser, packets)
                print("Chromium", browser.version)
            finally:
                browser.close()
        if output.exists():
            parser.error("output appeared during capture")
        packets.rename(output)
    print(output)


if __name__ == "__main__":
    main()
