import sys

from PySide6.QtWidgets import QApplication

from ui.main_window import WaveCast


def load_stylesheet(app):
    try:
        with open("style.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass




if __name__ == "__main__":
    app = QApplication(sys.argv)
    load_stylesheet(app)

    window = WaveCast()
    window.show()
    sys.exit(app.exec())
