import time, re
import requests
from bs4 import BeautifulSoup

UA = {'User-Agent': 'Mozilla/5.0 (compatible; AIA-Bot/1.0; +https://example.com/bot)'}

def fetch_designazioni(url: str):
    """Restituisce una lista di dict: [{ 'partita': 'Team A - Team B', 'arbitro': 'Nome Cognome' }, ...]
    Heuristics: prova a mappare colonne per header 'gara' e 'arbitro'; altrimenti fallback euristico.
    """
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'lxml')

    table = soup.find('table')
    if not table:
        # Fallback: prende tutte le righe che sembrano contenere match e arbitro
        return _heuristic_rows(soup)

    # Prova con header
    header_row = table.find('tr')
    headers = []
    if header_row:
        headers = [th.get_text(strip=True).lower() for th in header_row.find_all(['th','td'])]

    gara_idx = _find_index(headers, ('gara','partita','incontro','match'))
    arbitro_idx = _find_index(headers, ('arbitro','direttore di gara','director'))

    rows = []
    for tr in table.find_all('tr')[1 if header_row else 0:]:
        tds = tr.find_all('td')
        if not tds:
            continue
        partita = None
        arbitro = None
        if gara_idx is not None and gara_idx < len(tds):
            partita = tds[gara_idx].get_text(" ", strip=True)
        if arbitro_idx is not None and arbitro_idx < len(tds):
            arbitro = tds[arbitro_idx].get_text(" ", strip=True)

        # Fallback euristici per riga
        if not partita:
            partita = _guess_match_from_cells(tds)
        if not arbitro:
            arbitro = _guess_referee_from_cells(tds)

        if partita and arbitro:
            rows.append({"partita": _normalize_match(partita), "arbitro": _normalize_name(arbitro)})

    if not rows:
        rows = _heuristic_rows(soup)
    # Polite delay tra chiamate
    time.sleep(1.5)
    return rows

def _find_index(headers, keys):
    if not headers:
        return None
    for i, h in enumerate(headers):
        for k in keys:
            if k in h:
                return i
    return None

def _guess_match_from_cells(tds):
    texts = [td.get_text(" ", strip=True) for td in tds]
    # Cerca pattern come "Team A - Team B" / "Team A – Team B"
    for tx in texts:
        if re.search(r'\b-\b|–| vs ', tx, flags=re.IGNORECASE):
            # scarta se troppo corto o lungo
            if 3 < len(tx) < 120:
                return tx
    # altrimenti prendi la cella più 'lunga' come match
    if texts:
        return max(texts, key=len)
    return None

def _guess_referee_from_cells(tds):
    texts = [td.get_text(" ", strip=True) for td in tds]
    for tx in texts:
        m = re.search(r'(?i)arbitro:?\s*(.*)', tx)
        if m:
            return m.group(1).strip()
    # prova l'ultima cella come nome
    if texts:
        cand = texts[-1].strip()
        # rimuovi eventuali label
        cand = re.sub(r'(?i)arbitro:?\s*', '', cand).strip()
        return cand
    return None

def _normalize_match(s: str) -> str:
    s = re.sub(r'\s+', ' ', s).strip()
    # normalizza separatore
    s = s.replace(' – ', ' - ').replace('–', '-')
    return s

def _normalize_name(s: str) -> str:
    s = re.sub(r'\s+', ' ', s).strip()
    # rimuove parentesi o note
    s = re.sub(r'\(.*?\)', '', s).strip()
    return s

def _heuristic_rows(soup):
    rows = []
    for tr in soup.find_all('tr'):
        tds = tr.find_all('td')
        if not tds:
            continue
        partita = _guess_match_from_cells(tds)
        arbitro = _guess_referee_from_cells(tds)
        if partita and arbitro:
            rows.append({"partita": _normalize_match(partita), "arbitro": _normalize_name(arbitro)})
    return rows
