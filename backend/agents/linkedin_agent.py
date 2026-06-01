import re
from pathlib import Path
from urllib.parse import quote_plus, urlsplit, urlunsplit

from playwright.async_api import BrowserContext, Page, async_playwright
from sqlalchemy.orm import Session

from core.config import settings
from models.domain import ApprovalRequest, BrowserAction, Job, Screenshot, SearchHistory, WorkflowRun
from schemas.intelligence import ExtractedJob


class LinkedInAgent:
    def __init__(self, db: Session, organization_id: str, user_id: str):
        self.db = db
        self.organization_id = organization_id
        self.user_id = user_id

    async def login(self, page: Page) -> bool:
        if not settings.linkedin_email or not settings.linkedin_password:
            return False
        try:
            await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded", timeout=30000)
            if await self.is_authenticated(page):
                return True
            username = page.locator("#username")
            password = page.locator("#password")
            if not await username.count() or not await password.count():
                return await self.is_authenticated(page)
            await username.fill(settings.linkedin_email, timeout=10000)
            await password.fill(settings.linkedin_password, timeout=10000)
            await page.click("button[type='submit']", timeout=10000)
            await page.wait_for_load_state("domcontentloaded", timeout=30000)
            await page.wait_for_timeout(1500)
            return await self.is_authenticated(page)
        except Exception:
            return await self.is_authenticated(page)

    async def _new_context(self, playwright) -> tuple[BrowserContext, object | None]:
        state_path = Path(settings.linkedin_storage_state)
        if state_path.exists():
            browser = await playwright.chromium.launch(headless=settings.browser_headless)
            context = await browser.new_context(storage_state=str(state_path))
            return context, browser
        context = await playwright.chromium.launch_persistent_context(
            settings.linkedin_user_data_dir,
            headless=settings.browser_headless,
        )
        return context, None

    async def search_jobs(self, keywords: str, location: str, limit: int = 10) -> dict:
        run = WorkflowRun(
            organization_id=self.organization_id,
            user_id=self.user_id,
            workflow_type="linkedin_job_search",
            status="running",
            state_json={"keywords": keywords, "location": location, "limit": limit},
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        Path(settings.screenshots_dir).mkdir(parents=True, exist_ok=True)
        screenshot_path = str(Path(settings.screenshots_dir) / f"linkedin-{run.id}.png")
        jobs: list[ExtractedJob] = []
        mode = "live"
        async with async_playwright() as p:
            context, browser = await self._new_context(p)
            page = await context.new_page()
            logged_in = await self.login(page)
            url = (
                "https://www.linkedin.com/jobs/search/?"
                f"keywords={quote_plus(keywords)}&location={quote_plus(location)}"
            )
            await page.goto(url, wait_until="domcontentloaded")
            await self.scroll_jobs(page)
            await page.screenshot(path=screenshot_path, full_page=True)
            jobs = await self.extract_job_cards(page, limit)
            jobs = [await self.extract_job(job, page) for job in jobs]
            is_authenticated = await self.is_authenticated(page)
            if not logged_in and not is_authenticated:
                mode = "public_or_sessionless"
            elif Path(settings.linkedin_storage_state).exists():
                mode = "saved_session"
            else:
                mode = "persistent_profile"
            await context.close()
            if browser:
                await browser.close()

        saved = [self.save_job(job) for job in jobs]
        self.db.add(
            SearchHistory(
                organization_id=self.organization_id,
                user_id=self.user_id,
                source="LinkedIn",
                query_json={"keywords": keywords, "location": location, "limit": limit, "mode": mode},
                result_count=len(saved),
            )
        )
        self.db.add(Screenshot(workflow_run_id=run.id, path=screenshot_path, metadata_json={"source": "linkedin"}))
        self.db.add(
            BrowserAction(
                workflow_run_id=run.id,
                action="linkedin_search_jobs",
                url="https://www.linkedin.com/jobs/search/",
                result_json={"jobs_saved": len(saved), "mode": mode},
            )
        )
        run.status = "completed"
        run.state_json = {**run.state_json, "jobs_saved": len(saved), "screenshot_path": screenshot_path}
        self.db.commit()
        return {"jobs_saved": len(saved), "jobs": jobs, "screenshot_path": screenshot_path, "mode": mode}

    async def prepare_connection_dm_approvals(self, limit: int, message_template: str) -> dict:
        candidates: list[dict] = []
        mode = "saved_session" if Path(settings.linkedin_storage_state).exists() else "persistent_profile"
        async with async_playwright() as p:
            context, browser = await self._new_context(p)
            page = await context.new_page()
            try:
                await page.goto("https://www.linkedin.com/mynetwork/invitation-manager/", wait_until="domcontentloaded")
                await page.wait_for_timeout(1500)
                candidates = await page.locator("body").evaluate(
                    """(body) => {
                        const cards = Array.from(document.querySelectorAll("[data-view-name*='invitation'], .invitation-card, li"));
                        return cards.slice(0, 60).map(card => {
                          const name =
                            card.querySelector("[dir='ltr'] span[aria-hidden='true']")?.innerText ||
                            card.querySelector(".invitation-card__title")?.innerText ||
                            card.querySelector("strong")?.innerText ||
                            "";
                          const headline =
                            card.querySelector(".invitation-card__subtitle")?.innerText ||
                            card.querySelector("p")?.innerText ||
                            "";
                          const profile = card.querySelector("a[href*='/in/']")?.href || "";
                          return {name: name.trim(), headline: headline.trim(), profile_url: profile};
                        }).filter(item => item.name || item.profile_url);
                    }"""
                )
            finally:
                await context.close()
                if browser:
                    await browser.close()
        created = 0
        for candidate in candidates[:limit]:
            name = candidate.get("name") or "there"
            body = message_template.replace("{name}", name.split()[0] if name else "there")
            self.db.add(
                ApprovalRequest(
                    organization_id=self.organization_id,
                    user_id=self.user_id,
                    action_type="linkedin_accept_and_dm",
                    payload_json={
                        "candidate": candidate,
                        "dm_draft": body,
                        "requires_manual_final_send": True,
                    },
                )
            )
            created += 1
        self.db.commit()
        return {"approvals_created": created, "candidates": candidates[:limit], "mode": mode}

    async def is_authenticated(self, page: Page) -> bool:
        cookies = await page.context.cookies("https://www.linkedin.com")
        cookie_names = {cookie["name"] for cookie in cookies}
        return "li_at" in cookie_names

    async def scroll_jobs(self, page: Page) -> None:
        for _ in range(5):
            await page.mouse.wheel(0, 1600)
            await page.wait_for_timeout(600)

    async def extract_job_cards(self, page: Page, limit: int) -> list[ExtractedJob]:
        cards = await page.locator(
            ".base-card, .job-search-card, .jobs-search-results__list-item, .job-card-container"
        ).evaluate_all(
            """nodes => nodes.slice(0, 80).map(card => {
                const link = card.querySelector("a[href*='/jobs/view/']");
                const title =
                  card.querySelector(".base-search-card__title")?.innerText ||
                  card.querySelector(".job-card-list__title")?.innerText ||
                  card.querySelector(".job-card-container__link")?.innerText ||
                  link?.innerText || "";
                const company =
                  card.querySelector(".base-search-card__subtitle")?.innerText ||
                  card.querySelector(".job-search-card__subtitle-link")?.innerText ||
                  card.querySelector(".artdeco-entity-lockup__subtitle")?.innerText ||
                  "";
                const location =
                  card.querySelector(".job-search-card__location")?.innerText ||
                  card.querySelector(".job-card-container__metadata-item")?.innerText ||
                  "";
                const posted =
                  card.querySelector("time")?.getAttribute("datetime") ||
                  card.querySelector("time")?.innerText ||
                  "";
                return {
                  title: (title || "").trim(),
                  company: (company || "").trim(),
                  location: (location || "").trim(),
                  url: link?.href || "",
                  posted_date: (posted || "").trim()
                };
            })"""
        )
        jobs: list[ExtractedJob] = []
        seen: set[str] = set()
        for card in cards:
            title = self.clean_text(str(card.get("title") or ""))
            url = self.normalize_url(str(card.get("url") or ""))
            if not title or not url or url in seen:
                continue
            seen.add(url)
            jobs.append(
                ExtractedJob(
                    title=title[:220],
                    company=self.clean_text(str(card.get("company") or "")) or "Unknown company",
                    location=self.clean_text(str(card.get("location") or "")) or None,
                    url=url,
                    description="",
                    posted_date=self.clean_text(str(card.get("posted_date") or "")) or None,
                )
            )
            if len(jobs) >= limit:
                break
        return jobs

    async def extract_job(self, extracted: ExtractedJob, search_page: Page) -> ExtractedJob:
        detail = await search_page.context.new_page()
        try:
            await detail.goto(extracted.url, wait_until="domcontentloaded", timeout=25000)
            await detail.wait_for_timeout(1200)
            payload = await detail.evaluate(
                """() => {
                    const pick = selectors => {
                      for (const selector of selectors) {
                        const node = document.querySelector(selector);
                        const text = node?.innerText?.trim();
                        if (text) return text;
                      }
                      return "";
                    };
                    const title = pick([
                      ".top-card-layout__title",
                      ".jobs-unified-top-card__job-title",
                      "h1"
                    ]);
                    const company = pick([
                      ".topcard__org-name-link",
                      ".top-card-layout__card .topcard__flavor",
                      ".jobs-unified-top-card__company-name",
                      "a[href*='/company/']"
                    ]);
                    const location = pick([
                      ".topcard__flavor--bullet",
                      ".jobs-unified-top-card__bullet",
                      ".jobs-unified-top-card__primary-description-container"
                    ]);
                    const description = pick([
                      ".show-more-less-html__markup",
                      ".jobs-description-content__text",
                      "#job-details",
                      ".description__text"
                    ]);
                    const posted = document.querySelector("time")?.getAttribute("datetime") ||
                      document.querySelector("time")?.innerText || "";
                    const body = document.body?.innerText || "";
                    const salaryMatch = body.match(/(?:\\$|USD|INR|₹)\\s?[\\d,.]+(?:\\s?(?:-|to)\\s?(?:\\$|USD|INR|₹)?\\s?[\\d,.]+)?/i);
                    return { title, company, location, description, posted_date: posted, salary: salaryMatch?.[0] || "" };
                }"""
            )
            detail_title = self.clean_text(payload.get("title"))
            if detail_title.lower() in {"join linkedin", "linkedin login, sign in"}:
                detail_title = ""
            return ExtractedJob(
                title=detail_title or extracted.title,
                company=self.clean_text(payload.get("company")) or extracted.company,
                location=self.clean_text(payload.get("location")) or extracted.location,
                url=extracted.url,
                description=self.clean_text(payload.get("description")) or extracted.description,
                salary=self.clean_text(payload.get("salary")) or extracted.salary,
                posted_date=self.clean_text(payload.get("posted_date")) or extracted.posted_date,
            )
        except Exception:
            return extracted
        finally:
            await detail.close()

    def save_job(self, extracted: ExtractedJob) -> Job:
        existing = self.find_existing_job(extracted.url)
        if existing:
            existing.title = extracted.title or existing.title
            existing.company = extracted.company or existing.company
            existing.location = extracted.location or existing.location
            existing.description = extracted.description or existing.description
            existing.salary = extracted.salary or existing.salary
            existing.posted_date = extracted.posted_date or existing.posted_date
            self.db.flush()
            return existing
        job = Job(
            organization_id=self.organization_id,
            source="LinkedIn",
            title=extracted.title,
            company=extracted.company,
            description=extracted.description,
            location=extracted.location,
            url=extracted.url,
            salary=extracted.salary,
            posted_date=extracted.posted_date,
        )
        self.db.add(job)
        self.db.flush()
        return job

    def find_existing_job(self, url: str) -> Job | None:
        from sqlalchemy import select

        normalized = self.normalize_url(url)
        return self.db.scalar(
            select(Job).where(Job.organization_id == self.organization_id, Job.url == normalized, Job.deleted_at.is_(None))
        )

    def normalize_url(self, url: str) -> str:
        parts = urlsplit(url)
        return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))

    def clean_text(self, value: object) -> str:
        text = str(value or "")
        text = re.sub(r"\s+", " ", text).strip()
        return text
