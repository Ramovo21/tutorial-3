"""Render the offline deck, export PDF and check for text overflowing its box."""
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
PREVIEWS = OUT / "previews"
PREVIEWS.mkdir(exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EDGE, headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    page.goto((OUT / "Tutorial_3_LMS.html").as_uri())
    page.evaluate("document.body.classList.add('capture')")
    page.evaluate("document.fonts.ready")
    count = page.locator(".slide").count()
    overflows = []
    for index in range(count):
        page.evaluate("index => window.showSlide(index)", index)
        page.screenshot(path=str(PREVIEWS / f"slide_{index+1:02d}.png"))
        issues = page.locator(".slide.active .txt").evaluate_all("""elements => elements.filter(e => e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2).map(e => ({text:e.textContent, height:e.clientHeight, actualHeight:e.scrollHeight, width:e.clientWidth, actualWidth:e.scrollWidth}))""")
        overflows.extend({"slide": index + 1, **issue} for issue in issues)
    page.pdf(path=str(OUT / "Tutorial_3_LMS.pdf"), prefer_css_page_size=True, print_background=True)
    page.evaluate("document.body.classList.remove('capture')")
    page.evaluate("window.showSlide(0)")
    page.keyboard.press("ArrowRight")
    assert page.locator("#counter").inner_text() == "2 / 18"
    page.keyboard.press("n")
    assert page.locator("#notes").is_visible()
    browser.close()

with ZipFile(OUT / "Tutorial_3_LMS.pptx") as pptx:
    slides = [n for n in pptx.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
    notes = [n for n in pptx.namelist() if n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml")]
    assert len(slides) == len(notes) == 18

thumb_w, thumb_h, gap = 384, 216, 18
sheet = Image.new("RGB", (3*(thumb_w+gap)+gap, 6*(thumb_h+38)+gap), "#1c2638")
draw = ImageDraw.Draw(sheet)
for index in range(18):
    with Image.open(PREVIEWS / f"slide_{index+1:02d}.png") as im:
        im.thumbnail((thumb_w,thumb_h))
        x, y = gap + (index%3)*(thumb_w+gap), gap + (index//3)*(thumb_h+38)
        sheet.paste(im,(x,y))
        draw.text((x,y+thumb_h+6),f"SLIDE {index+1:02d}",fill="white")
sheet.save(OUT / "slide_overview.png")
(OUT / "layout_check.json").write_text(json.dumps(overflows,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Rendered {count} slides; {len(overflows)} text overflow warnings; exported PDF.")
for item in overflows:
    print(json.dumps(item,ensure_ascii=False))
