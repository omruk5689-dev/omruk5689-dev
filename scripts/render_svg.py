#!/usr/bin/env python3
"""Render an SVG to a PNG with an offscreen WebKit view.

This is the one build step that needs a browser.  The shell that owns this
repository has WebKit2GTK available; the rendered PNGs are cached in
scripts/sources so the normal card build only needs Pillow.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE", "1")
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")

try:
    import gi
except ImportError as exc:  # pragma: no cover - depends on the host
    sys.exit(f"render_svg.py needs PyGObject and WebKit2GTK: {exc}")

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gdk, GLib, Gtk, WebKit2  # noqa: E402


def render(src: Path, out: Path, width: int, height: int, settle_ms: int) -> None:
    view = WebKit2.WebView()
    view.set_size_request(width, height)
    window = Gtk.OffscreenWindow()
    window.set_default_size(width, height)
    window.add(view)
    window.show_all()

    def capture() -> bool:
        gdk_window = window.get_window()
        if gdk_window is not None:
            pixbuf = Gdk.pixbuf_get_from_window(gdk_window, 0, 0, width, height)
            if pixbuf is not None:
                out.parent.mkdir(parents=True, exist_ok=True)
                pixbuf.savev(str(out), "png", [], [])
                print(out)
        Gtk.main_quit()
        return False

    def on_load(_view, event) -> None:
        if event == WebKit2.LoadEvent.FINISHED:
            GLib.timeout_add(settle_ms, capture)

    view.connect("load-changed", on_load)
    view.load_uri(src.resolve().as_uri())
    GLib.timeout_add(12000, Gtk.main_quit)
    Gtk.main()
    window.destroy()


def main() -> None:
    parser = argparse.ArgumentParser(description="Render an SVG with WebKit2GTK.")
    parser.add_argument("src", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("width", nargs="?", type=int, default=1440)
    parser.add_argument("height", nargs="?", type=int, default=800)
    parser.add_argument(
        "--settle-ms",
        type=int,
        default=700,
        help="wait after the load event before grabbing the pixels",
    )
    args = parser.parse_args()
    render(args.src, args.out, args.width, args.height, args.settle_ms)


if __name__ == "__main__":
    main()
