import time, urllib.parse
import requests
from bs4 import BeautifulSoup

BASE = "https://www.tuttocampo.it"
UA = {'User-Agent': 'Mozilla/5.0 (compatible; AIA-Bot/1.0; +https://example.com/bot)'}

def find_match_url(match_title: str):
    """Prova a trovare il link della partita su Tuttocampo.
    Restituisce un URL assoluto o None. In ogni caso ritorna sempre anche il link di ricerca come fallback.
    """
    query = urllib.parse.quote(match_title)
    search_url = f"{BASE}/Ricerca?cerca={query}"
    try:
        r = requests.get(search_url, headers=UA, timeout=30)
        r.raise_for_status()
    except Exception:
        return None, search_url

    soup = BeautifulSoup(r.text, 'lxml')
    # Euristiche: prova link che contengono "Partita", "Gara", "Match" o che hanno data/ora
    candidates = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        text = a.get_text(" ", strip=True)
        if any(key in href for key in ("/Partita/", "/Gara/", "/Match/")):
            candidates.append(href)
        elif text and match_title.split(' - ')[0].lower() in text.lower():
            candidates.append(href)
    abs_url = None
    if candidates:
        abs_url = candidates[0]
        if abs_url.startswith('/'):
            abs_url = BASE + abs_url
        elif abs_url.startswith('http'):
            pass
        else:
            abs_url = BASE + '/' + abs_url.lstrip('/')

    # Polite delay
    time.sleep(1.5)
    return abs_url, search_url
