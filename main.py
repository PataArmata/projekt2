import sys
from PyQt5.QtWidgets import QApplication
from gui.okno_glowne import OknoGlowne


if __name__ == "__main__":
    app = QApplication(sys.argv)
    okno = OknoGlowne()
    okno.show()
    sys.exit(app.exec_())