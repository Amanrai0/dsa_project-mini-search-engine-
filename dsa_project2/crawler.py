import asyncio
import re
import json
from collections import deque, defaultdict
from urllib.parse import urljoin, urlparse
from urllib import robotparser
from playwright.async_api import async_playwright
import random

def setup_robots(start_url, user_agent = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/15.0 Mobile/15E148 Safari/604.1"
)
):
    rp = robotparser.RobotFileParser()
    rp.set_url(urljoin(start_url, "/robots.txt"))
    try:
        rp.read()
    except:
        pass
    return rp

def keyword_score(text, keywords):
    counts = {}
    for kw in keywords:
        matches = re.findall(re.escape(kw), text, re.IGNORECASE)
        counts[kw] = len(matches)
    return counts

async def safe_goto(page, url, retries=3):
    for attempt in range(retries):
        try:
            await page.goto(url, timeout=45000, wait_until="domcontentloaded")
            await page.wait_for_selector("body", timeout=10000)
            return True
        except Exception as e:
            print(f"Retry {attempt+1} for {url}")
            print("Error:", e)
            await asyncio.sleep(2)

    return False

async def crawl(start_url, keywords, max_pages=10):
    user_agent = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/15.0 Mobile/15E148 Safari/604.1"
    )

    rp = setup_robots(start_url, user_agent)

    visited = set()
    queue = deque([start_url])

    documents = {}
    titles = {}
    index = defaultdict(set)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,   # change to False if blocked
            args=[
                "--disable-blink-features=AutomationControlled"
            ]
        )

        context = await browser.new_context(
            user_agent=user_agent,
            viewport={"width": 1280, "height": 720},
            java_script_enabled=True
        )

        page = await context.new_page()


        while queue and len(visited) < max_pages:
            url = queue.popleft()
            url = url.split("#")[0].rstrip("/")

            if url in visited:
                continue

            if not rp.can_fetch(user_agent, url):
                continue

            try:
                print(f"Crawling: {url}")
                await page.goto(url, timeout=45000, wait_until="networkidle")
                await page.wait_for_selector("body",timeout=10000)

                visited.add(url)

                text = await page.inner_text("body")
                title = await page.title()

                documents[url] = text
                titles[url] = title

                kw_counts = keyword_score(text, keywords)

                for kw, count in kw_counts.items():
                    if count > 0:
                        index[kw.lower()].add(url)

                links = await page.eval_on_selector_all(
                    "a[href]",
                    "elements => elements.map(e => e.href)"
                )

                for link in links:
                    clean_link = link.split("#")[0].rstrip("/")

                    if urlparse(clean_link).netloc == urlparse(start_url).netloc:
                        if clean_link not in visited and clean_link not in queue:
                            queue.append(clean_link)

                await asyncio.sleep(random.uniform(1.5, 3.5))

            except Exception as e:
                print("ERROR:", e)
                continue


        await browser.close()

    save_data(documents, titles, index)

def save_data(documents, titles, index):
    with open("documents.json", "w") as f:
        json.dump(documents, f)

    with open("titles.json", "w") as f:
        json.dump(titles, f)

    with open("index.json", "w") as f:
        json.dump({k: list(v) for k, v in index.items()}, f)

if __name__ == "__main__":
    print("Run via Flask app (app.py)")

