import aiohttp
import asyncio
from crawl import extract_page_data

class AssyncCrawler:
    def __init__(
        self,
        base_url: str,
        page_data: dict,
        lock,
        semaphore,
        max_pages: int
    ):
        self.base_url = base_url
        self.page_data = page_data
        self.lock = lock
        self.semaphore = semaphore
        self.session = None
        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = []

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url) -> bool:
        async with self.lock:
            if len(self.page_data) >= self.max_pages:
                for task in self.all_tasks:
                    task.cancel()
                return False
            return normalized_url in self.page_data

    async def get_html(self, url: str) -> str:
        async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response:

                if response.status >= 400:
                    raise RuntimeError(f"HTTP error {response.status}")

                content_type = response.headers.get("Content-Type", "")
                if "text/html" not in content_type:
                    raise RuntimeError("Not an HTML response")

                return await response.text()

    async def crawl_page(self, base_url, current_url=None) -> dict:
        html = await self.get_html(current_url)

        async with self.lock:
            self.page_data[current_url] = extract_page_data(html, current_url)

        tasks = []
        
        for url in self.page_data[current_url]['outgoing_link_urls']:
            if await self.add_page_visit(url):
                continue
            
            async with self.semaphore:
                task = asyncio.create_task(self.crawl_page(base_url, url))
                tasks.append(task)

        self.all_tasks += tasks
        await asyncio.gather(*tasks, return_exceptions=True)
        
        return self.page_data

    async def crawl(self):
        return await self.crawl_page(self.base_url, self.base_url)

        
