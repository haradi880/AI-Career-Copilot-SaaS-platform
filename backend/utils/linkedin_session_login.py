import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

from core.config import settings


async def main() -> None:
    state_path = Path(settings.linkedin_storage_state)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            settings.linkedin_user_data_dir,
            headless=False,
        )
        page = await context.new_page()
        await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
        print("\nA browser window opened.")
        print("Log in to LinkedIn manually, including Google login or 2FA if needed.")
        print("When LinkedIn is fully loaded, come back here and press Enter.\n")
        input("Press Enter after LinkedIn login is complete...")
        await context.storage_state(path=str(state_path))
        await context.close()
        print(f"Saved LinkedIn session to {state_path}")


if __name__ == "__main__":
    asyncio.run(main())
