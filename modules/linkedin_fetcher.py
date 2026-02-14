# modules/linkedin_fetcher.py
import requests
import re
from typing import Optional

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 " \
             "(KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"

def fetch_linkedin_about(url: str, timeout: int = 6) -> Optional[str]:
    """
    Try to fetch the LinkedIn public page and extract a bio/about snippet.
    Returns None on failure (caller should fallback to pasted text).
    This is a best-effort helper for demo / mock mode.
    """
    if not url or not (url.startswith("http://") or url.startswith("https://")):
        return None
    try:
        headers = {"User-Agent": USER_AGENT}
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code != 200:
            return None
        html = resp.text

        # Try Open Graph description first
        match = re.search(r'<meta property="og:description" content="([^"]+)"', html, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        # Try generic meta description
        match = re.search(r'<meta name="description" content="([^"]+)"', html, re.IGNORECASE)
        if match:
            return match.group(1).strip()

        # Very naive fallback: find a <section> or <p> with "About" or "Summary"
        about_match = re.search(r'(?i)(about|summary)[\s\S]{0,200}?<p[^>]*>([^<]{50,400})</p>', html)
        if about_match:
            return about_match.group(2).strip()

        return None
    except Exception:
        # Don't raise - caller will ask user to paste text
        return None
