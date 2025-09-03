import requests

def send_message(token: str, chat_id: str, text: str, disable_web_page_preview: bool=True):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": disable_web_page_preview
    }
    try:
        requests.post(url, data=payload, timeout=15)
    except Exception:
        # Silenzioso: in produzione potresti voler fare logging
        pass
