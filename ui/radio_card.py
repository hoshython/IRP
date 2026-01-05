from PySide6.QtCore import Qt, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class MarqueeLabel(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.offset = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_offset)
        self.setFixedWidth(280)
        self.setMinimumWidth(280)
        self.setMaximumWidth(280)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def update_offset(self):
        self.offset -= 1
        text_width = self.fontMetrics().horizontalAdvance(self.text())
        if self.offset < -text_width:
            self.offset = self.width()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        text_width = self.fontMetrics().horizontalAdvance(self.text())

        if text_width <= self.width():
            super().paintEvent(event)
            self.timer.stop()
        else:
            if not self.timer.isActive():
                self.timer.start(30)

            y = (self.height() + self.fontMetrics().ascent()) // 2 - 2
            painter.drawText(self.offset, y, self.text())

    def leaveEvent(self, event):
        super().leaveEvent(event)


class RadioCard(QWidget):
    play_clicked = Signal(str, bool)

    def __init__(self, station):
        super().__init__()
        self.station = station
        self.is_playing = False
        self.setObjectName("RadioCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.icon_label = QLabel()
        self.play_btn = QPushButton(self.icon_label)
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 15, 8)
        self.setFixedWidth(450)

        self.icon_label.setFixedSize(55, 55)
        self.icon_label.setStyleSheet("border-radius:27px; background:#E0E0E0;")

        self.play_btn.setFixedSize(55, 55)
        self.play_btn.setText("▶")
        self.play_btn.setObjectName("OverlayPlayBtn")
        self.play_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 0, 0, 100);
                color: white;
                border-radius: 27px;
                font-size: 20px;
                border: none;
            }
            QPushButton:hover {
                background-color: rgba(98, 0, 238, 180);
            }
        """)
        self.play_btn.clicked.connect(self._on_btn_clicked)

        vbox = QVBoxLayout()
        self.name_lbl = MarqueeLabel(self.station.name)
        self.name_lbl.setObjectName("StationName")
        self.tags_lbl = MarqueeLabel(self.station.tags)
        self.tags_lbl.setObjectName("StationTags")
        self.tags_lbl.setStyleSheet("color: #757575; font-size: 11px;")
        vbox.addWidget(self.name_lbl)
        vbox.addWidget(self.tags_lbl)

        layout.addWidget(self.icon_label)
        layout.addLayout(vbox)
        layout.addStretch()

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 30))
        self.setGraphicsEffect(shadow)

    def _on_btn_clicked(self):
        self.play_clicked.emit(self.station.stream_url, self.is_playing)

    @Slot(bool)
    def set_playing_status(self, playing: bool):
        self.is_playing = playing
        self.play_btn.setText("■" if playing else "▶")
        if playing:
            self.play_btn.setStyleSheet(
                "background-color: rgba(98, 0, 238, 150); color: white; border-radius: 27px; font-size: 20px; border: none;"
            )
        else:
            self.play_btn.setStyleSheet(
                "background-color: rgba(0, 0, 0, 100); color: white; border-radius: 27px; font-size: 20px; border: none;"
            )

    @Slot(QPixmap)
    def update_thumbnail(self, pix):
        if not pix.isNull():
            self.icon_label.setPixmap(
                pix.scaled(
                    55,
                    55,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
