import scrapy
from crawlers.base_spider import BaseSpider
from selectolax.parser import HTMLParser
from datetime import datetime
from utils.helpers import clean_text, absolutize, extract_requirements_from_text
from utils.logger import get_logger

logger = get_logger("oxford")

class OxfordSpider(BaseSpider):
    name = "oxford"
    start_urls = ["https://www.ox.ac.uk/admissions/undergraduate/courses"]

    custom_settings = {
        "FEEDS": {
            "outputs/oxford_universities.jsonl": {"format": "jsonlines"},
            "outputs/oxford_colleges.jsonl": {"format": "jsonlines"},
            "outputs/oxford_programs.jsonl": {"format": "jsonlines"},
            "outputs/oxford_applications.jsonl": {"format": "jsonlines"},
        }
    }

    def parse(self, response):
        uni = {
            "id": 1003,
            "name": "University of Oxford",
            "aliases": ["Oxford","牛津大学"],
            "location": "Oxford, England, UK",
            "website": "https://www.ox.ac.uk/",
            "founded_year": 1096,
            "logo_url": "https://www.ox.ac.uk/sites/default/files/favicon.ico",
        }
        yield uni

        tree = HTMLParser(response.text)
        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and "/courses/" in href and "undergraduate" in href:
                url = absolutize("https://www.ox.ac.uk", href)
                yield response.follow(url, callback=self.parse_program)

    def parse_program(self, response):
        tree = HTMLParser(response.text)
        name = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else "Program"
        name = clean_text(name)
        pid = abs(hash(response.url)) % 1000000
        big_text = " ".join([p.text(strip=True) for p in tree.css("p")])
        reqs = extract_requirements_from_text(big_text)
        program = {
            "id": pid,
            "college_id": 30000,
            "degree_type": "UG",
            "name": name,
            "website": response.url,
            "duration": "3 years",
            "requirements": reqs,
        }
        yield program

        apps = [p.text(strip=True) for p in tree.css("p") if "apply" in p.text(strip=True).lower() or "deadline" in p.text(strip=True).lower()]
        deadline = next((t for t in apps if "deadline" in t.lower()), "TBA")
        application = {
            "id": pid + 60000,
            "program_id": pid,
            "system": "UCAS",
            "deadline": deadline,
            "materials": ["Personal Statement", "Teacher Reference"],
            "essays": [t for t in apps if "essay" in t.lower()],
            "valid_from": datetime.utcnow().isoformat(),
            "valid_to": None,
            "is_current": True,
        }
        yield application

# from crawlers.base_crawler import BaseCrawler
# from selectolax.parser import HTMLParser
# from datetime import datetime

# class OxfordCrawler(BaseCrawler):
#     name = "oxford"
#     start_urls = ["https://www.ox.ac.uk/admissions/undergraduate/courses"]

#     custom_settings = {
#         "FEEDS": {
#             "outputs/oxford_universities.jsonl": {"format": "jsonlines"},
#             "outputs/oxford_colleges.jsonl": {"format": "jsonlines"},
#             "outputs/oxford_programs.jsonl": {"format": "jsonlines"},
#             "outputs/oxford_applications.jsonl": {"format": "jsonlines"},
#         }
#     }

#     def parse(self, response):
#         tree = HTMLParser(response.text)
#         uni = {
#             "id": 1003,
#             "name": "University of Oxford",
#             "aliases": ["Oxford", "牛津大学"],
#             "location": "Oxford, England, UK",
#             "website": "https://www.ox.ac.uk/",
#             "founded_year": 1096,
#             "logo_url": "https://www.ox.ac.uk/sites/default/files/favicon.ico",
#         }
#         yield uni

#         for node in tree.css("div.view-content a[href*='/admissions/undergraduate/courses/']"):
#             url = self.absolutize("https://www.ox.ac.uk", node.attributes.get("href", ""))
#             yield response.follow(url, callback=self.parse_program)

#     def parse_program(self, response):
#         tree = HTMLParser(response.text)
#         name = self.clean_text(tree.css_first("h1").text(strip=True))
#         pid = abs(hash(name)) % 1000000

#         yield {
#             "id": pid,
#             "college_id": 30000,
#             "degree_type": "UG",
#             "name": name,
#             "website": response.url,
#             "duration": "3 years",
#             "requirements": {"IELTS": "7.0+", "A-levels": "AAA"},
#         }

#         yield {
#             "id": pid + 60000,
#             "program_id": pid,
#             "system": "UCAS",
#             "deadline": "2025-10-15",
#             "materials": ["Personal Statement", "Teacher Reference"],
#             "essays": ["Why Oxford essay (if applicable)"],
#             "valid_from": datetime.utcnow().isoformat(),
#             "valid_to": None,
#             "is_current": True,
#         }
