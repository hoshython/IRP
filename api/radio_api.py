import json

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from models import RadioStation


class RadioAPI(QObject):
    results_ready = Signal(list)
    error = Signal(str)
    debug = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.manager = QNetworkAccessManager(self)
        self._current_reply: QNetworkReply | None = None

    def search(self, query: str):
        if self._current_reply:
            self.debug.emit("Aborting previous request")
            self._current_reply.abort()
            self._current_reply.deleteLater()

        url = f"https://all.api.radio-browser.info/json/stations/search?name={query}&limit=20&order=clickcount&reverse=true"
        self.debug.emit(f"=== API REQUEST ===\nURL: {url}")

        request = QNetworkRequest(QUrl(url))
        request.setHeader(QNetworkRequest.KnownHeaders.UserAgentHeader, "WaveCast/1.0")

        reply = self.manager.get(request)
        self._current_reply = reply

        reply.finished.connect(lambda r=reply: self._handle_reply(r))
        reply.errorOccurred.connect(
            lambda e: self.debug.emit(f"Network error enum: {e}")
        )

    def _handle_reply(self, reply: QNetworkReply):
        self.debug.emit("=== API RESPONSE ===")
        self.debug.emit(f"Qt error: {reply.error()}")
        self.debug.emit(
            f"HTTP status: {reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)}"
        )

        if reply.error() != QNetworkReply.NetworkError.NoError:
            self.error.emit(reply.errorString())
            reply.deleteLater()
            return

        try:
            data = reply.readAll().data().decode("utf-8")
            raw = json.loads(data)
            stations = [
                RadioStation(
                    name=item.get("name", "Unknown"),
                    tags=item.get("tags", ""),
                    stream_url=item.get("url_resolved", ""),
                    favicon=item.get("favicon", ""),
                )
                for item in raw
            ]
            self.results_ready.emit(stations)
        except Exception as e:
            self.error.emit(str(e))

        reply.deleteLater()
        self._current_reply = None

    def cancel(self):
        if self._current_reply:
            self.debug.emit("Cancelling active request")
            self._current_reply.abort()
            self._current_reply.deleteLater()
            self._current_reply = None
