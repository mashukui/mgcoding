#!/usr/bin/env python3
"""抓取「马哥的python小屋」界面截图，用于 README 预览。

依赖：
    pip install playwright pillow
    python -m playwright install chromium   # 本机已装 Chrome 可跳过

用法（在仓库根目录执行）：
    python scripts/capture_screenshots.py
    python scripts/capture_screenshots.py --base-url https://mgcoding.com --output docs/screenshots

默认输出 4 张图：
    home-light.jpg   首页（日间）
    home-dark.jpg    首页（夜间）
    tutorial.jpg     教程页
    mobile.jpg       移动端首页
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image
from playwright.sync_api import Browser, Playwright, sync_playwright

HIDE_SCROLLBAR = "html{scrollbar-width:none}html::-webkit-scrollbar{display:none}"

# (文件名, 路径, 视口宽, 视口高, 主题, 是否移动端)
SHOTS = [
    ("home-light.jpg", "/", 1440, 900, "light", False),
    ("home-dark.jpg", "/", 1440, 900, "dark", False),
    ("tutorial.jpg", "/tutorial/lists/", 1440, 900, "light", False),
    ("mobile.jpg", "/", 390, 844, "light", True),
]


def launch_browser(pw: Playwright) -> Browser:
    """优先使用本机 Chrome，失败则回退到 Playwright 自带的 Chromium。"""
    try:
        return pw.chromium.launch(channel="chrome", headless=True)
    except Exception:
        return pw.chromium.launch(headless=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="抓取 mgcoding.com 界面截图")
    parser.add_argument("--base-url", default="https://mgcoding.com", help="站点地址")
    parser.add_argument("--output", default="docs/screenshots", help="输出目录")
    parser.add_argument("--width", type=int, default=1280, help="桌面截图输出宽度")
    parser.add_argument("--mobile-width", type=int, default=640, help="移动端截图输出宽度")
    parser.add_argument("--wait", type=int, default=800, help="页面加载后的等待毫秒数")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = launch_browser(pw)

        for filename, path, viewport_w, viewport_h, theme, is_mobile in SHOTS:
            context = browser.new_context(
                viewport={"width": viewport_w, "height": viewport_h},
                device_scale_factor=2 if is_mobile else 1,
                is_mobile=is_mobile,
                has_touch=is_mobile,
                locale="zh-CN",
            )
            page = context.new_page()
            page.add_init_script(
                f"localStorage.setItem('mage-python-theme','{theme}')"
            )
            page.goto(base_url + path, wait_until="load", timeout=60000)
            page.add_style_tag(content=HIDE_SCROLLBAR)
            page.wait_for_timeout(args.wait)

            temp_png = output / (filename.replace(".jpg", ".png"))
            page.screenshot(path=str(temp_png), full_page=False)
            context.close()

            target_width = args.mobile_width if is_mobile else args.width
            image = Image.open(temp_png).convert("RGB")
            target_height = round(image.height * target_width / image.width)
            image = image.resize((target_width, target_height), Image.LANCZOS)
            image.save(
                output / filename,
                "JPEG",
                quality=90,
                optimize=True,
                progressive=True,
            )
            temp_png.unlink()
            print(f"saved {output / filename} ({target_width}x{target_height})")

        browser.close()


if __name__ == "__main__":
    main()
