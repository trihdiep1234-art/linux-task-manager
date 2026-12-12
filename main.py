"""Start the Linux Task Manager desktop application."""

import argparse
import sys

from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    parser = argparse.ArgumentParser(description="Linux Task Manager")
    parser.add_argument("--mock", action="store_true", help="Use sample data")
    args = parser.parse_args()

    app = QApplication([sys.argv[0]])
    app.setStyle("Fusion")
    window = MainWindow(mock_mode=args.mock)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
