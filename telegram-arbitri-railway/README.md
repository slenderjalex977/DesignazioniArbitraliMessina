# Bot Telegram Designazioni AIA → Tuttocampo (Railway)

Bot che legge le designazioni arbitri dal sito AIA Sicilia, cerca la partita su Tuttocampo e pubblica su un canale Telegram.

## Variabili d'ambiente
- `TELEGRAM_TOKEN` — token del bot (da @BotFather)
- `TELEGRAM_CHAT_ID` — es. `@mio_canale` oppure l'ID numerico
- `URL_AIA` — URL della pagina designazioni AIA Sicilia
- `POLL_INTERVAL_SECONDS` — intervallo in secondi tra un controllo e l'altro (default 3600)

## Avvio locale
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # poi compila con i tuoi valori
python main.py
```

## Deploy su Railway
- Effettua push del progetto su un repo GitHub
- Crea un nuovo progetto su Railway e collega il repo
- Imposta le variabili in **Variables**
- (Consigliato) Aggiungi un **Volume** montato su `/data` per persistenza
- Il servizio userà il `Procfile` con `worker: python main.py`
