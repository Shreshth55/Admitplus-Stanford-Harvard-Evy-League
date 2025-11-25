import scrapy
from crawlers.base_spider import BaseSpider
from selectolax.parser import HTMLParser
from datetime import datetime
from utils.helpers import clean_text, absolutize, extract_requirements_from_text
from utils.logger import get_logger

logger = get_logger("berkeley")

class BerkeleySpider(BaseSpider):
    name = "berkeley"
    start_urls = ["https://guide.berkeley.edu/"]

    custom_settings = {
        "FEEDS": {
            "outputs/berkeley_universities.jsonl": {"format": "jsonlines"},
            "outputs/berkeley_colleges.jsonl": {"format": "jsonlines"},
            "outputs/berkeley_programs.jsonl": {"format": "jsonlines"},
            "outputs/berkeley_applications.jsonl": {"format": "jsonlines"},
        }
    }

    def parse(self, response):
        uni = {
            "id": 1002,
            "name": "University of California, Berkeley",
            "aliases": ["UC Berkeley","Berkeley","加州大学伯克利分校"],
            "location": "Berkeley, CA, USA",
            "website": "https://www.berkeley.edu/",
            "founded_year": 1868,
            "logo_url": "https://www.berkeley.edu/favicon.ico",
        }
        yield uni

        tree = HTMLParser(response.text)
        # find pages that look like colleges or program lists
        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and ("/undergraduate/college" in href or "programs" in href or "/department/" in href):
                url = absolutize("https://guide.berkeley.edu", href)
                yield response.follow(url, callback=self.parse_section)

    def parse_section(self, response):
        tree = HTMLParser(response.text)
        title = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else (tree.css_first("h2").text(strip=True) if tree.css_first("h2") else "Berkeley Section")
        name = clean_text(title)
        cid = abs(hash(name)) % 100000
        college = {
            "id": cid,
            "university_id": 1002,
            "name": name,
            "website": response.url,
            "description": tree.css_first("p").text(strip=True) if tree.css_first("p") else ""
        }
        yield college

        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and ("program" in href or "/majors/" in href or "/degrees/" in href):
                url = absolutize("https://guide.berkeley.edu", href)
                yield response.follow(url, callback=self.parse_program, cb_kwargs={"college_id": cid})

    def parse_program(self, response, college_id):
        tree = HTMLParser(response.text)
        name = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else "Program"
        name = clean_text(name)
        pid = abs(hash(response.url)) % 1000000
        big_text = " ".join([p.text(strip=True) for p in tree.css("p")])
        reqs = extract_requirements_from_text(big_text)
        program = {
            "id": pid,
            "college_id": college_id,
            "degree_type": "UG" if "Bachelor" in name or "B.A." in name or "B.S." in name else "Masters",
            "name": name,
            "website": response.url,
            "duration": "4 years" if "UG" else "",
            "requirements": reqs,
        }
        yield program

        # application heuristics
        app_texts = [p.text(strip=True) for p in tree.css("p") if ("apply" in p.text(strip=True).lower() or "deadline" in p.text(strip=True).lower())]
        deadline = next((t for t in app_texts if "deadline" in t.lower()), "TBA")
        application = {
            "id": pid + 50000,
            "program_id": pid,
            "system": "UC Application",
            "deadline": deadline,
            "materials": ["Transcripts", "Personal Insight Questions"],
            "essays": [t for t in app_texts if "essay" in t.lower() or "personal insight" in t.lower()],
            "valid_from": datetime.utcnow().isoformat(),
            "valid_to": None,
            "is_current": True,
        }
        yield application

# from crawlers.base_crawler import BaseCrawler
# from selectolax.parser import HTMLParser
# from datetime import datetime

# class BerkeleyCrawler(BaseCrawler):
#     name = "berkeley"
#     start_urls = ["https://guide.berkeley.edu/"]

#     custom_settings = {
#         "FEEDS": {
#             "outputs/berkeley_universities.jsonl": {"format": "jsonlines"},
#             "outputs/berkeley_colleges.jsonl": {"format": "jsonlines"},
#             "outputs/berkeley_programs.jsonl": {"format": "jsonlines"},
#             "outputs/berkeley_applications.jsonl": {"format": "jsonlines"},
#         }
#     }

#     def parse(self, response):
#         tree = HTMLParser(response.text)
#         uni = {
#             "id": 1002,
#             "name": "University of California, Berkeley",
#             "aliases": ["UC Berkeley", "Berkeley", "加州大学伯克利分校"],
#             "location": "Berkeley, CA, USA",
#             "website": "https://www.berkeley.edu/",
#             "founded_year": 1868,
#             "logo_url": "https://www.berkeley.edu/favicon.ico",
#         }
#         yield uni

#         for node in tree.css("ul.nav li a[href*='/college-schools/']"):
#             url = self.absolutize("https://guide.berkeley.edu", node.attributes.get("href", ""))
#             yield response.follow(url, callback=self.parse_college)

#     def parse_college(self, response):
#         tree = HTMLParser(response.text)
#         name = self.clean_text(tree.css_first("h1").text(strip=True)) if tree.css_first("h1") else "Unknown"
#         cid = abs(hash(name)) % 100000
#         college = {
#             "id": cid,
#             "university_id": 1002,
#             "name": name,
#             "website": response.url,
#         }
#         yield college

#         for prog in tree.css("a[href*='/programs/']"):
#             url = self.absolutize("https://guide.berkeley.edu", prog.attributes.get("href", ""))
#             yield response.follow(url, callback=self.parse_program, cb_kwargs={"college_id": cid})

#     def parse_program(self, response, college_id):
#         tree = HTMLParser(response.text)
#         name = self.clean_text(tree.css_first("h1").text(strip=True))
#         degree = "UG" if "B.A" in name or "B.S" in name else "Masters"
#         pid = abs(hash(name)) % 1000000

#         yield {
#             "id": pid,
#             "college_id": college_id,
#             "degree_type": degree,
#             "name": name,
#             "website": response.url,
#             "duration": "4 years" if degree == "UG" else "2 years",
#             "requirements": {"TOEFL": "90+", "GPA": ">=3.2"},
#         }

#         yield {
#             "id": pid + 50000,
#             "program_id": pid,
#             "system": "UC Application",
#             "deadline": "2025-11-30",
#             "materials": ["Transcripts", "Personal Insight Questions"],
#             "essays": ["PIQs (7 short essays)"],
#             "valid_from": datetime.utcnow().isoformat(),
#             "valid_to": None,
#             "is_current": True,
#         }
