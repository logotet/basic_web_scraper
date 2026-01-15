import sys
import asyncio
from async_crawler import AssyncCrawler
from datetime import datetime
from csv_report import write_csv_report

async def main_async():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)

    if len(sys.argv) == 2:
        max_concurrency = 5
        max_pages = 10

    if len(sys.argv) == 3:
        max_concurrency = sys.argv[2]
        max_pages = 10

    if len(sys.argv) == 4:
        max_concurrency = sys.argv[2]
        max_pages = sys.argv[3]
    
    if len(sys.argv) > 4:
        print("too many arguments provided"  )
        sys.exit(1)

    url = sys.argv[1]
    print(f"starting crawl of: {url}") 

    before = datetime.now()

    await crawl_site_async(url, max_concurrency, max_pages)  

    after = datetime.now()
    print(after - before)

async def crawl_site_async(url, max_concurrency, max_pages):
    async with AssyncCrawler(
        base_url = url,
        page_data = {},
        lock = asyncio.Lock(),
        semaphore = asyncio.Semaphore(int(max_concurrency)),
        max_pages=int(max_pages)
    )as crawler:
        result = await crawler.crawl()
        write_csv_report(result.values())

if __name__ == "__main__":
    asyncio.run(main_async())
