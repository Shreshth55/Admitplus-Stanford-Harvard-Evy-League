import scrapy
from crawlers.base_spider import BaseSpider
from selectolax.parser import HTMLParser
from datetime import datetime
from utils.helpers import clean_text, absolutize, extract_requirements_from_text
from utils.logger import get_logger

logger = get_logger("stanford")

class StanfordSpider(BaseSpider):
    name = "stanford"
    start_urls = ["https://bulletin.stanford.edu/programs"]

    custom_settings = {
        "FEEDS": {
            "outputs/stanford_universities.jsonl": {"format": "jsonlines"},
            "outputs/stanford_colleges.jsonl": {"format": "jsonlines"},
            "outputs/stanford_programs.jsonl": {"format": "jsonlines"},
            "outputs/stanford_applications.jsonl": {"format": "jsonlines"},
        }
    }

    def parse(self, response):
        # University meta
        uni = {
            "id": 1001,
            "name": "Stanford University",
            "aliases": ["Stanford","斯坦福大学"],
            "location": "Stanford, CA, USA",
            "website": "https://www.stanford.edu/",
            "founded_year": 1891,
            "logo_url": "https://www.stanford.edu/favicon.ico",
        }
        yield uni

        tree = HTMLParser(response.text)

        # find links that look like program lists or schools/departments
        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and ("/programs/" in href or "/pages/" in href or "/departments" in href or "/department" in href):
                url = absolutize("https://bulletin.stanford.edu", href)
                yield response.follow(url, callback=self.parse_section)

    def parse_section(self, response):
        tree = HTMLParser(response.text)
        # get a sensible heading
        name = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else tree.css_first("h2").text(strip=True) if tree.css_first("h2") else "Stanford Section"
        name = clean_text(name)
        college_id = abs(hash(name)) % 100000
        college = {
            "id": college_id,
            "university_id": 1001,
            "name": name,
            "website": response.url,
            "description": tree.css_first("p").text(strip=True) if tree.css_first("p") else ""
        }
        yield college

        # follow program links found on page
        for a in tree.css("a"):
            href = a.attributes.get("href","")
            if href and "/programs/" in href:
                url = absolutize("https://bulletin.stanford.edu", href)
                yield response.follow(url, callback=self.parse_program, cb_kwargs={"college_id": college_id})

    def parse_program(self, response, college_id):
        tree = HTMLParser(response.text)
        name = tree.css_first("h1").text(strip=True) if tree.css_first("h1") else "Program"
        name = clean_text(name)
        pid = abs(hash(response.url)) % 1000000
        # find textual block to extract requirements
        big_text = " ".join([p.text(strip=True) for p in tree.css("div.section p")]) if tree.css("div.section p") else (tree.css_first("div.content").text(strip=True) if tree.css_first("div.content") else "")
        reqs = extract_requirements_from_text(big_text)
        program = {
            "id": pid,
            "college_id": college_id,
            "degree_type": "Masters" if "master" in name.lower() or "ms" in name.lower() else ("UG" if "bachelor" in name.lower() or "bs" in name.lower() else "PhD"),
            "name": name,
            "website": response.url,
            "duration": "",
            "requirements": reqs,
        }
        yield program

        # application heuristic: search for deadline or application words
        app_texts = []
        for p in tree.css("p"):
            t = p.text(strip=True)
            if t and ("apply" in t.lower() or "deadline" in t.lower() or "application" in t.lower()):
                app_texts.append(t)
        deadline = next((t for t in app_texts if "deadline" in t.lower()), "TBA")
        application = {
            "id": pid + 40000,
            "program_id": pid,
            "system": "Graduate Portal" if "graduate" in big_text.lower() else "Application Portal",
            "deadline": deadline,
            "materials": ["Transcripts", "LORs", "CV"],
            "essays": [t for t in app_texts if "statement" in t.lower() or "essay" in t.lower()] or [],
            "valid_from": datetime.utcnow().isoformat(),
            "valid_to": None,
            "is_current": True,
        }
        yield application

# from crawlers.base_crawler import BaseCrawler
# from selectolax.parser import HTMLParser
# from datetime import datetime
# import json

# class StanfordCrawler(BaseCrawler):
#     name = "stanford"
#     start_urls = ["https://bulletin.stanford.edu/programs"]

#     custom_settings = {
#         "FEEDS": {
#             "outputs/stanford_universities.jsonl": {"format": "jsonlines"},
#             "outputs/stanford_colleges.jsonl": {"format": "jsonlines"},
#             "outputs/stanford_programs.jsonl": {"format": "jsonlines"},
#             "outputs/stanford_applications.jsonl": {"format": "jsonlines"},
#         }
#     }

#     def parse(self, response):
#         tree = HTMLParser(response.text)

#         # University basics
#         uni = {
#             "id": 1001,
#             "name": "Stanford University",
#             "aliases": ["Stanford", "斯坦福大学"],
#             "location": "Stanford, CA, USA",
#             "website": "https://www.stanford.edu/",
#             "founded_year": 1891,
#             "logo_url": "https://www.stanford.edu/favicon.ico",
#         }
#         yield uni

#         # Colleges or schools
#         for node in tree.css("div.card a[href*='/school/']"):
#             college_url = self.absolutize("https://bulletin.stanford.edu", node.attributes.get("href", ""))
#             yield response.follow(college_url, callback=self.parse_college)

#     def parse_college(self, response):
#         tree = HTMLParser(response.text)
#         college_name = self.clean_text(tree.css_first("h1").text(strip=True)) if tree.css_first("h1") else "Unknown"
#         college_id = abs(hash(college_name)) % 100000

#         college = {
#             "id": college_id,
#             "university_id": 1001,
#             "name": college_name,
#             "website": response.url,
#             "description": self.clean_text(tree.css_first("p").text(strip=True)) if tree.css_first("p") else "",
#         }
#         yield college

#         # Programs listed on the college page
#         for program_node in tree.css("a[href*='/programs/']"):
#             prog_url = self.absolutize("https://bulletin.stanford.edu", program_node.attributes.get("href", ""))
#             yield response.follow(prog_url, callback=self.parse_program, cb_kwargs={"college_id": college_id})

#     def parse_program(self, response, college_id):
#         tree = HTMLParser(response.text)
#         name = self.clean_text(tree.css_first("h1").text(strip=True)) if tree.css_first("h1") else "Unknown Program"
#         degree = "Masters" if "master" in name.lower() else "UG" if "bachelor" in name.lower() else "PhD"
#         prog_id = abs(hash(name)) % 1000000

#         requirements = {
#             "GRE": "optional",
#             "TOEFL": "100+",
#             "GPA": ">=3.5"
#         }

#         program = {
#             "id": prog_id,
#             "college_id": college_id,
#             "degree_type": degree,
#             "name": name,
#             "website": response.url,
#             "duration": "2 years" if degree == "Masters" else "Varies",
#             "requirements": requirements,
#         }
#         yield program

#         # Fake example application info for demonstration
#         application = {
#             "id": prog_id + 40000,
#             "program_id": prog_id,
#             "system": "Graduate Application Portal",
#             "deadline": "2025-12-05",
#             "materials": ["Transcripts", "2-3 LORs", "CV", "TOEFL/IELTS"],
#             "essays": ["Statement of Purpose (1000 words)"],
#             "valid_from": datetime.utcnow().isoformat(),
#             "valid_to": None,
#             "is_current": True,
#         }
#         yield application
