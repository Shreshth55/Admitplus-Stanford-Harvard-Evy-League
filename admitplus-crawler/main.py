"""
main.py
- Run all spiders sequentially (stanford, berkeley, oxford, nus)
- After crawl finishes, run postprocess.py
- Accepts --scope argument (universities|programs|deadlines). For now it affects logging only.
"""

import argparse
from scrapy.crawler import CrawlerProcess 
import settings as settings_module
from scrapy.utils.project import get_project_settings
from crawlers.stanford_spider import StanfordSpider
from crawlers.berkeley_spider import BerkeleySpider
from crawlers.oxford_spider import OxfordSpider
from crawlers.nus_spider import NUSSpider
import postprocess
from utils.logger import get_logger
logger = get_logger("main")

def run(spiders):
    s = get_project_settings()
    # load our settings.py into the settings object
    for k, v in vars(settings_module).items():
        if k.isupper():
            s.set(k, v)
    process = CrawlerProcess(settings=s)
    for sp in spiders:
        logger.info(f"Starting spider: {sp.name}")
        process.crawl(sp)
    process.start()  # blocks until all finished

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", choices=["universities","programs","deadlines"], default="universities")
    args = parser.parse_args()
    logger.info(f"Running main with --scope={args.scope}")
    # run all spiders (they each yield universities/colleges/programs/applications)
    run([StanfordSpider, BerkeleySpider, OxfordSpider, NUSSpider])
    # postprocess outputs for normalization & versioning
    postprocess.merge_all()



# --- Patch added manually ---
# class PageCoroutine:
#     """Compatibility patch: represent a coroutine call to a Playwright Page object."""
#     def __init__(self, method: str, *args, **kwargs):
#         self.method = method
#         self.args = args
#         self.kwargs = kwargs

# # Entry script placeholder.
# if __name__ == "__main__":
#     print("Please read README.md for how to run the spiders.")