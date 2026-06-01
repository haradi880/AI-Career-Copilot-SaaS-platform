from pathlib import Path

from playwright.async_api import async_playwright

from core.config import settings


class BrowserAgent:
    async def inspect_page(self, url: str, screenshot_name: str) -> dict:
        Path(settings.screenshots_dir).mkdir(parents=True, exist_ok=True)
        screenshot_path = str(Path(settings.screenshots_dir) / screenshot_name)
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=settings.browser_headless)
            page = await browser.new_page()
            await page.goto(url, wait_until="domcontentloaded")
            title = await page.title()
            text = await page.locator("body").inner_text(timeout=5000)
            await page.screenshot(path=screenshot_path, full_page=True)
            await browser.close()
        return {"title": title, "text": text[:20000], "screenshot_path": screenshot_path}

