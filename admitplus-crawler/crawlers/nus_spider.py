import scrapy
from crawlers.base_spider import BaseSpider
from selectolax.parser import HTMLParser
from datetime import datetime
from utils.helpers import clean_text, absolutize, extract_requirements_from_text
from utils.logger import get_logger

logger = get_logger("nus")

class NUSSpider(BaseSpider):
    name = "nus"
    start_urls = ["https://www.nus.edu.sg/education"]

    custom_settings = {
        "FEEDS": {
            "outputs/nus_universities.jsonl": {"format": "jsonlines"},
            "outputs/nus_colleges.jsonl": {"format": "jsonlines"},
            "outputs/nus_programs.jsonl": {"format": "jsonlines"},
            "outputs/nus_applications.jsonl": {"format": "jsonlines"},
        }
    }

    def parse(self, response):
        uni = {
            "id": 1004,
            "name": "National University of Singapore",
            "aliases": ["NUS","新加坡国立大学"],
            "location": "Singapore",
            "website": "https://www.nus.edu.sg/",
            "founded_year": 1905,
            "logo_url": "https://www.nus.edu.sg/images/default-source/base/logo.png",
        }
        yield uni
        tree = HTMLParser(response.text)
        # follow programme links heuristically
        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and ("/programmes" in href or "/undergraduate" in href or "/graduate" in href):
                url = absolutize("https://www.nus.edu.sg", href)
                yield response.follow(url, callback=self.parse_program)

    def parse_program(self, response):
        tree = HTMLParser(response.text)
        name = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else (tree.css_first("h2").text(strip=True) if tree.css_first("h2") else "Program")
        name = clean_text(name)
        pid = abs(hash(response.url)) % 1000000
        big_text = " ".join([p.text(strip=True) for p in tree.css("p")])
        reqs = extract_requirements_from_text(big_text)
        program = {
            "id": pid,
            "college_id": 40000,
            "degree_type": "UG" if "undergrad" in response.url.lower() or "bachelors" in name.lower() else "Masters",
            "name": name,
            "website": response.url,
            "duration": "",
            "requirements": reqs,
        }
        yield program

        apps = [p.text(strip=True) for p in tree.css("p") if "apply" in p.text(strip=True).lower() or "deadline" in p.text(strip=True).lower()]
        deadline = next((t for t in apps if "deadline" in t.lower()), "TBA")
        application = {
            "id": pid + 70000,
            "program_id": pid,
            "system": "NUS Application Portal",
            "deadline": deadline,
            "materials": ["Transcripts", "Personal Statement"],
            "essays": [t for t in apps if "essay" in t.lower()],
            "valid_from": datetime.utcnow().isoformat(),
            "valid_to": None,
            "is_current": True,
        }
        yield application

# from crawlers.base_crawler import BaseCrawler
# from selectolax.parser import HTMLParser
# from datetime import datetime

# class NUSCrawler(BaseCrawler):
#     name = "nus"
#     start_urls = ["https://www.nus.edu.sg/education/undergraduate"]

#     custom_settings = {
#         "FEEDS": {
#             "outputs/nus_universities.jsonl": {"format": "jsonlines"},
#             "outputs/nus_colleges.jsonl": {"format": "jsonlines"},
#             "outputs/nus_programs.jsonl": {"format": "jsonlines"},
#             "outputs/nus_applications.jsonl": {"format": "jsonlines"},
#         }
#     }

#     def parse(self, response):
#         tree = HTMLParser(response.text)
#         uni = {
#             "id": 1004,
#             "name": "National University of Singapore",
#             "aliases": ["NUS", "新加坡国立大学"],
#             "location": "Singapore",
#             "website": "https://www.nus.edu.sg/",
#             "founded_year": 1905,
#             "logo_url": "https://www.nus.edu.sg/images/default-source/base/logo.png",
#         }
#         yield uni

#         for node in tree.css("a[href*='/education/undergraduate/']"):
#             url = self.absolutize("https://www.nus.edu.sg", node.attributes.get("href", ""))
#             yield response.follow(url, callback=self.parse_program)

#     def parse_program(self, response):
#         tree = HTMLParser(response.text)
#         name = self.clean_text(tree.css_first("h1").text(strip=True))
#         pid = abs(hash(name)) % 1000000

#         yield {
#             "id": pid,
#             "college_id": 40000,
#             "degree_type": "UG",
#             "name": name,
#             "website": response.url,
#             "duration": "4 years",
#             "requirements": {"IELTS": "6.5+", "SAT": "1350+"},
#         }

#         yield {
#             "id": pid + 70000,
#             "program_id": pid,
#             "system": "NUS Application Portal",
#             "deadline": "2025-03-31",
#             "materials": ["Transcripts", "Personal Statement"],
#             "essays": ["Personal Essay (~500 words)"],
#             "valid_from": datetime.utcnow().isoformat(),
#             "valid_to": None,
#             "is_current": True,
#         }
