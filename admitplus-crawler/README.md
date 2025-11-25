# Project: University Information Crawler

## Goal
Build a crawler to collect structured data for world-class universities. Start with 4 targets:
- Stanford University 
- University of California, Berkeley (UC Berkeley)
- University of Oxford
- National University of Singapore (NUS)

The system should capture:
1) University basics
2) Colleges/Schools/Faculties
3) Academic Programs (Undergraduate / Master’s / PhD)
4) Application portals, deadlines, required materials, and essay prompts
5) Scheduled refresh with change detection + versioning for deadlines/materials

## Deliverables
- Python source code with clear structure
- Config-driven spiders for the 4 universities
- Normalized outputs (JSON Lines or CSV) per entity
- Simple run script & README
- (Nice-to-have) DB writer (SQLite/Postgres) using the provided schema

## Tech Stack (recommended)
- Scrapy (or requests + BeautifulSoup)
- selectolax or lxml for parsing
- Optional Playwright (for heavy JS pages)
- Logging + retry + polite rate limits
- Output: JSONL/CSV (and/or DB via SQLAlchemy)

## Data Model

### universities
- id (int): unique university_id (e.g., Stanford=1001)
- name (str): official English name
- aliases (list[str]): e.g., ["Stanford", "斯坦福大学"]
- location (str)
- website (str)
- founded_year (int?)
- logo_url (str?)

### colleges
- id (int)
- university_id (int) → universities.id
- name (str)
- website (str?)
- description (str?)

### programs
- id (int)
- college_id (int) → colleges.id
- degree_type (enum): UG | Masters | PhD
- name (str)
- website (str?)
- duration (str?)
- requirements (obj): GRE/TOEFL/IELTS/GPA…

### applications (versioned)
- id (int)
- program_id (int) → programs.id
- system (str?): e.g., "Common App", "UC Application", "Graduate Portal"
- deadline (str? ISO date or raw)
- materials (list[str])
- essays (list[str])
- valid_from (datetime)
- valid_to (datetime?)
- is_current (bool)

**Versioning rule**: if (system, deadline, materials, essays) change for the same program_id, close old row (set valid_to, is_current=false) and insert a new current row.

## Seed URLs (suggested)
- Stanford: https://www.stanford.edu/ , https://bulletin.stanford.edu/
- Berkeley: https://www.berkeley.edu/ , https://guide.berkeley.edu/
- Oxford: https://www.ox.ac.uk/ , UG: https://www.ox.ac.uk/admissions/undergraduate , Grad: https://www.ox.ac.uk/admissions/graduate
- NUS: https://www.nus.edu.sg/ , https://www.nus.edu.sg/education

## Output examples (JSONL)

universities.jsonl
{"id":1001,"name":"Stanford University","aliases":["Stanford","斯坦福大学"],"location":"Stanford, CA, USA","website":"https://www.stanford.edu/","founded_year":1891,"logo_url":"https://www.stanford.edu/favicon.ico"}

programs.jsonl
{"id":51001,"college_id":21001,"degree_type":"Masters","name":"MS Computer Science","website":"https://cs.stanford.edu/academics/masters","duration":"2 years","requirements":{"GRE":"optional","TOEFL":"100+","GPA":">=3.5"}}

applications.jsonl
{"id":90001,"program_id":51001,"system":"Graduate Application Portal","deadline":"2025-12-05","materials":["Transcripts","2-3 LORs","CV","TOEFL/IELTS"],"essays":["Statement of Purpose (1000 words)"],"valid_from":"2025-09-01T00:00:00Z","valid_to":null,"is_current":true}

## Crawling Rules
- Respect robots.txt; set delays and concurrency politely.
- Retry on 5xx; handle pagination; normalize text; absolutize URLs.
- Use Playwright only when essential.

## Scheduling & Change Detection
- Accept --scope: universities|programs|deadlines
- Cron: refresh deadlines weekly Aug–Jan; monthly otherwise.
- Change detection: hash of (system, deadline, materials, essays).

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py  # or: scrapy crawl <name>
```

## Definition of Done
- 4 universities covered; non-empty universities.jsonl, colleges.jsonl, programs.jsonl, applications.jsonl.
- ≥3 colleges per university; ≥3 programs per college; at least one application row per program (deadline or TBA).
- One-command run; logs show summary of inserted/updated application records.
