from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSlider,
    QLabel,
)
from PySide6.QtCore import Qt, QThreadPool, Slot
from PySide6.QtGui import QPixmap
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput

from api.radio_api import RadioAPI
from ui.radio_card import RadioCard
from ui.icon_worker import IconWorker



class WaveCast(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WaveCast Pro")
        self.setFixedWidth(500)
        self.setMinimumHeight(600)
        self.resize(500, 750)

        self.api = RadioAPI(self)
        self.threadpool = QThreadPool()
        self.threadpool.setMaxThreadCount(6)
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.vol_icon = None
        self.cards_dict = {}
        self._setup_connections()
        self.player.playbackStateChanged.connect(self._handle_state_change)
        self._init_ui()

    def _handle_state_change(self, state):
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.status_lbl.setText("Playing Live...")
        elif state == QMediaPlayer.PlaybackState.StoppedState:
            self.status_lbl.setText("Stopped")

    def _setup_connections(self):
        self.api.results_ready.connect(self.display_results)
        self.api.error.connect(lambda msg: self.status_lbl.setText(f"Error: {msg}"))

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search radio...")
        self.search_input.returnPressed.connect(self.start_search)

        btn = QPushButton("Search")
        btn.setObjectName("SearchBtn")
        btn.clicked.connect(self.start_search)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(btn)
        layout.addLayout(search_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("scrollArea")
        self.container = QWidget()
        self.container.setObjectName("container")
        self.results_layout = QVBoxLayout(self.container)
        self.results_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.container)
        layout.addWidget(scroll)

        footer = QHBoxLayout()
        self.status_lbl = QLabel("Ready")
        stop_btn = QPushButton("STOP")
        stop_btn.setObjectName("StopBtn")
        stop_btn.clicked.connect(self.stop_audio)


        self.vol_icon = QLabel("🔊")
        self.vol_icon.setStyleSheet("font-size: 18px; margin-right: 5px;")
        vol_slider = QSlider(Qt.Orientation.Horizontal)
        vol_slider.setRange(0, 100)
        vol_slider.setValue(70)
        vol_slider.setFixedWidth(80)
        vol_slider.setFixedWidth(80)
        vol_slider.valueChanged.connect(self.update_volume_ui)
        vol_slider.valueChanged.connect(lambda v: self.audio_output.setVolume(v / 100))

        footer.addWidget(stop_btn)
        footer.addWidget(self.status_lbl)
        footer.addStretch()
        footer.addWidget(self.vol_icon)
        footer.addWidget(vol_slider)
        layout.addLayout(footer)

    def start_search(self):
        query = self.search_input.text().strip()
        if query:
            self.status_lbl.setText("Searching...")
            self.clear_results()
            self.api.search(query)

    def clear_results(self):
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.cards_dict.clear()

    @Slot(list)
    def display_results(self, stations):
        for i, s in enumerate(stations):
            card = RadioCard(s)
            card.play_clicked.connect(self.play_station)
            self.results_layout.addWidget(card)
            self.cards_dict[i] = card

            if s.favicon:
                worker = IconWorker(i, s.favicon)
                worker.signals.icon_loaded.connect(self.on_icon_ready)
                self.threadpool.start(worker)

        self.status_lbl.setText(f"Found {len(stations)} stations")

    @Slot(int)
    def update_volume_ui(self, value: int):
        self.audio_output.setVolume(value / 100)

        if value == 0:
            self.vol_icon.setText("🔇")
        elif value < 30:
            self.vol_icon.setText("🔈")
        elif value < 70:
            self.vol_icon.setText("🔉")
        else:
            self.vol_icon.setText("🔊")

    @Slot(int, QPixmap)
    def on_icon_ready(self, idx, pix):
        if idx in self.cards_dict:
            self.cards_dict[idx].update_thumbnail(pix)

    def play_station(self, url, already_playing):
        sender_card = self.sender()

        if already_playing:
            self.stop_audio()
            return
        self.status_lbl.setText("Buffering...")

        for card in self.cards_dict.values():
            card.set_playing_status(False)

        if url:
            self.player.setSource(url)
            self.player.play()
            if sender_card:
                sender_card.set_playing_status(True)
                self.status_lbl.setText(f"Playing: {sender_card.station.name}")

            if sender_card and hasattr(sender_card, 'set_playing_status'):
                sender_card.set_playing_status(True)

    def stop_audio(self):
        self.player.stop()
        self.status_lbl.setText("Stopped")
        for card in self.cards_dict.values():
            card.set_playing_status(False)


