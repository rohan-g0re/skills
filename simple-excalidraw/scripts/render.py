"""Render .excalidraw scene files to PNG.

Headless Chromium (Playwright) loads render_template.html, which imports the
real @excalidraw/excalidraw exportToSvg from esm.sh and draws the scene into
the page. The resulting <svg> is screenshotted, so the output carries the
hand-drawn Excalifont/Virgil faces that the library embeds itself.

Setup (once):
    pip install -r scripts/requirements.txt
    python -m playwright install chromium

Usage:
    python render.py <file.excalidraw> [more.excalidraw ...]
                     [--out DIR | --output FILE] [--scale N] [--width N]
"""

import argparse
import json
import os
import sys

PADDING = 40
MAX_WIDTH = 1920
MIN_HEIGHT = 600
MIN_WIDTH = 400
READY_TIMEOUT_MS = 90000
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_template.html")
INSTALL_HINT = (
    "Playwright or Chromium is not installed. Run:\n"
    "  pip install -r scripts/requirements.txt\n"
    "  python -m playwright install chromium"
)


def die(message):
    sys.stderr.write("error: %s\n" % message)
    sys.exit(1)


def load_scene(path):
    """Read and validate one .excalidraw file, returning its parsed scene."""
    if not os.path.isfile(path):
        die("not a file: %s" % path)
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            scene = json.load(handle)
    except ValueError as exc:
        die("%s is not valid JSON (%s)" % (path, exc))
    if not isinstance(scene, dict):
        die("%s does not contain an Excalidraw scene object" % path)
    if scene.get("type") != "excalidraw":
        die('%s has type %r, expected "excalidraw"' % (path, scene.get("type")))
    elements = scene.get("elements")
    if not isinstance(elements, list) or not elements:
        die("%s has no elements to render" % path)
    scene.setdefault("appState", {})
    scene.setdefault("files", {})
    return scene


def element_bounds(element):
    """Bounding box of one element; linear elements extend it by their points."""
    x = float(element.get("x") or 0)
    y = float(element.get("y") or 0)
    width = float(element.get("width") or 0)
    height = float(element.get("height") or 0)
    xs = [x, x + width]
    ys = [y, y + height]
    for point in element.get("points") or []:
        if isinstance(point, (list, tuple)) and len(point) >= 2:
            xs.append(x + float(point[0]))
            ys.append(y + float(point[1]))
    return min(xs), min(ys), max(xs), max(ys)


def scene_bounds(elements):
    boxes = [element_bounds(e) for e in elements
             if isinstance(e, dict) and not e.get("isDeleted")]
    if not boxes:
        return 0.0, 0.0, 0.0, 0.0
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def viewport_for(elements, forced_width):
    """Viewport big enough to hold the scene plus padding on every side."""
    left, top, right, bottom = scene_bounds(elements)
    width = int(round(right - left)) + 2 * PADDING
    height = int(round(bottom - top)) + 2 * PADDING
    width = forced_width if forced_width else min(width, MAX_WIDTH)
    return max(width, MIN_WIDTH), max(height, MIN_HEIGHT)


def output_path(source, out_dir, output_file):
    if output_file:
        return os.path.abspath(output_file)
    name = os.path.splitext(os.path.basename(source))[0] + ".png"
    base = os.path.abspath(out_dir) if out_dir else os.path.dirname(os.path.abspath(source))
    return os.path.join(base, name)


def render_one(page, scene, destination, forced_width):
    width, height = viewport_for(scene["elements"], forced_width)
    page.set_viewport_size({"width": width, "height": height})
    result = page.evaluate("arg => window.renderDiagram(arg.scene, arg.padding)",
                           {"scene": scene, "padding": PADDING})
    if not isinstance(result, dict) or not result.get("success"):
        reason = (result or {}).get("error") or "exportToSvg produced nothing"
        raise RuntimeError(reason)
    page.wait_for_function("window.__renderComplete === true", timeout=READY_TIMEOUT_MS)
    svg = page.query_selector("#root svg")
    if svg is None:
        raise RuntimeError("no <svg> was appended to #root")
    parent = os.path.dirname(destination)
    if parent:
        os.makedirs(parent, exist_ok=True)
    svg.screenshot(path=destination)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="render.py",
        description="Render .excalidraw files to PNG via headless Chromium.")
    parser.add_argument("files", nargs="+", metavar="FILE",
                        help=".excalidraw scene files to render")
    parser.add_argument("--out", metavar="DIR",
                        help="directory to write the PNGs into")
    parser.add_argument("--output", metavar="FILE",
                        help="exact PNG path (single input only)")
    parser.add_argument("--scale", type=float, default=2.0,
                        help="device pixel ratio of the PNG (default 2)")
    parser.add_argument("--width", type=int,
                        help="force the viewport width in CSS pixels")
    args = parser.parse_args(argv)
    if args.output and len(args.files) > 1:
        parser.error("--output takes a single input file; use --out DIR for several")
    if args.output and args.out:
        parser.error("--out and --output are mutually exclusive")
    if args.scale <= 0:
        parser.error("--scale must be positive")
    if args.width is not None and args.width <= 0:
        parser.error("--width must be positive")
    return args


def main():
    args = parse_args(sys.argv[1:])
    if not os.path.isfile(TEMPLATE):
        die("render_template.html is missing next to render.py")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        die(INSTALL_HINT)
        return

    jobs = [(path, load_scene(path), output_path(path, args.out, args.output))
            for path in args.files]
    template_url = "file:///" + TEMPLATE.replace(os.sep, "/").lstrip("/")

    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Exception as exc:
            if "Executable doesn" in str(exc) or "playwright install" in str(exc):
                die(INSTALL_HINT)
            die("could not launch Chromium: %s" % str(exc).splitlines()[0])
            return
        context = browser.new_context(viewport={"width": 1280, "height": 800},
                                      device_scale_factor=args.scale)
        page = context.new_page()
        try:
            page.goto(template_url, wait_until="load")
            page.wait_for_function("window.__moduleReady === true", timeout=READY_TIMEOUT_MS)
        except Exception as exc:
            browser.close()
            die("could not load the Excalidraw module from esm.sh (%s)"
                % str(exc).splitlines()[0])
            return
        for source, scene, destination in jobs:
            try:
                render_one(page, scene, destination, args.width)
            except Exception as exc:
                browser.close()
                die("failed to render %s: %s" % (source, str(exc).splitlines()[0]))
                return
            print(destination)
        browser.close()


if __name__ == "__main__":
    main()
