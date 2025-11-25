from selectolax.parser import HTMLParser
from urllib.parse import urljoin
import hashlib
import html

def clean_text(text: str) -> str:
    if not text:
        return ""
    return html.unescape(" ".join(text.split())).strip()

def absolutize(base: str, link: str) -> str:
    if not link:
        return base
    return urljoin(base, link)

def find_first_text(node, selectors):
    """Try multiple selectors and return first non-empty text."""
    for sel in selectors:
        el = node.css_first(sel)
        if el:
            t = el.text(strip=True)
            if t:
                return clean_text(t)
    return ""

def extract_requirements_from_text(text: str):
    """Heuristic extraction of GRE/TOEFL/IELTS/GPA from free text"""
    out = {}
    t = text or ""
    t_low = t.lower()
    if "gre" in t_low:
        out["GRE"] = "required" if "not required" not in t_low and "optional" not in t_low else "optional"
    if "toefl" in t_low:
        # attempt to capture a number after 'TOEFL'
        import re
        m = re.search(r"toefl.*?(\d{2,3})", t_low)
        out["TOEFL"] = m.group(1) if m else "see site"
    if "ielts" in t_low:
        import re
        m = re.search(r"ielts.*?(\d(?:\.\d)?)", t_low)
        out["IELTS"] = m.group(1) if m else "see site"
    if "gpa" in t_low:
        import re
        m = re.search(r"gpa[^0-9]*([0-9\.]+)", t_low)
        out["GPA"] = m.group(1) if m else "see site"
    return out

def hash_app(app_dict: dict) -> str:
    """Hash of application fields (system, deadline, materials, essays) for change detection."""
    key_elements = (
        str(app_dict.get("system","")) +
        str(app_dict.get("deadline","")) +
        "|".join(app_dict.get("materials",[])) +
        "|".join(app_dict.get("essays",[]))
    )
    return hashlib.md5(key_elements.encode("utf-8")).hexdigest()
