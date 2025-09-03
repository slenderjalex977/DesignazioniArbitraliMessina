import json, os, threading

class JsonStore:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"keys": []}, f)
        self._lock = threading.Lock()

    def _read(self):
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def has(self, key: str) -> bool:
        with self._lock:
            data = self._read()
            return key in data.get("keys", [])

    def add(self, key: str):
        with self._lock:
            data = self._read()
            if key not in data.get("keys", []):
                data.setdefault("keys", []).append(key)
                self._write(data)
