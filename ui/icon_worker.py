import requests
from PySide6.QtCore import QObject, QRunnable, Signal
from PySide6.QtGui import QPixmap


class WorkerSignals(QObject):
    icon_loaded = Signal(int, QPixmap)


class IconWorker(QRunnable):
    def __init__(self, card_id: int, url: str):
        super().__init__()
        self.card_id = card_id
        self.url = url
        self.signals = WorkerSignals()

    def run(self):
        if not self.url or not self.url.startswith("http"):
            return
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            resp = requests.get(self.url, headers=headers, timeout=5)
            resp.raise_for_status()
            pix = QPixmap()
            if pix.loadFromData(resp.content):
                self.signals.icon_loaded.emit(self.card_id, pix)
        except Exception:
            pass
