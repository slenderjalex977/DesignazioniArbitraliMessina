import os, time, logging, sys
from dotenv import load_dotenv

from aia import fetch_designazioni
from tuttocampo import find_match_url
from telegram_bot import send_message
from storage import JsonStore

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)

load_dotenv()

TOKEN = os.getenv('TELEGRAM_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
URL_AIA = os.getenv('URL_AIA', 'https://www.aia-figc.it/designazioni/sicilia/default.asp?gare=18-468')
INTERVAL = int(os.getenv('POLL_INTERVAL_SECONDS', '3600'))

if not TOKEN or not CHAT_ID:
    logging.error('Variabili TELEGRAM_TOKEN e TELEGRAM_CHAT_ID mancanti. Configura .env o Variables su Railway.')
    sys.exit(1)

# Usa volume persistente se presente, altrimenti cartella locale del progetto
DATA_PATH = os.getenv('DATA_PATH', '/data/inviati.json' if os.path.isdir('/data') else './data/inviati.json')
store = JsonStore(DATA_PATH)

def process_once():
    logging.info('Controllo nuove designazioni da AIA...')
    try:
        designazioni = fetch_designazioni(URL_AIA)
    except Exception as e:
        logging.exception('Errore nel fetch delle designazioni: %s', e)
        return

    logging.info('Trovate %d righe.', len(designazioni))
    for row in designazioni:
        partita = row.get('partita')
        arbitro = row.get('arbitro')
        if not partita or not arbitro:
            continue
        key = f"{partita} :: {arbitro}"
        if store.has(key):
            continue

        link, search_link = find_match_url(partita)
        details_link = link if link else search_link

        msg = (
            f"<b>🧭 Nuova designazione</b>\n"
            f"🏟️ <b>Gara:</b> {partita}\n"
            f"👨‍⚖️ <b>Arbitro:</b> {arbitro}\n"
            f"🔎 <b>Dettagli:</b> {details_link if details_link else 'Non trovata su Tuttocampo'}"
        )
        send_message(TOKEN, CHAT_ID, msg, disable_web_page_preview=False)
        store.add(key)
        logging.info('Inviata: %s', key)

if __name__ == '__main__':
    while True:
        process_once()
        logging.info('Sleep %ss...', INTERVAL)
        time.sleep(INTERVAL)
