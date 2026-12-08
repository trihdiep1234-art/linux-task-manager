
import sys
import argparse

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow

def main():

    parser = argparse.ArgumentParser(
        description="Linux Task Manager"
    )

    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run GUI with mock process data"
    )

    args = parser.parse_args()

    app = QApplication([sys.argv[0]])

    app.setStyle("Fusion")

    window = MainWindow(
        mock_mode=args.mock
    )

    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()