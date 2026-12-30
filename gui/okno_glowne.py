from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QSlider
)
from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QPainterPath

from model.symulacja import SymulacjaChlodzenia


class MojeOkno(QWidget):
    """Rysuje schemat instalacji (zbiorniki, rury, pompy, zawory) na podstawie modelu."""

    def __init__(self, symulacja: SymulacjaChlodzenia):
        super().__init__()
        self.symulacja = symulacja
        self.setMinimumSize(850, 450)
        self.setStyleSheet("background-color: #250066;")

    def _kolor_cieczy(self, temperatura: float) -> QColor:
        """Dobiera kolor cieczy na podstawie progów temperatury."""
        if temperatura < 30.0:
            return QColor("#4991d8")  # zimna - niebieski
        elif temperatura < 50.0:
            return QColor("#9a62b0")  # letnia - fioletowy
        elif temperatura < 65.0:
            return QColor("#f59540")  # ciepła - pomarańczowy
        else:
            return QColor("#e24a39")  # gorąca - czerwony

    def _rysuj_zbiornik(self, p: QPainter, x: int, y: int, w: int, h: int, zbiornik):
        # 1. Ciecz w środku
        if zbiornik.poziom > 0:
            h_cieczy = int(h * zbiornik.poziom)
            y_start = y + h - h_cieczy
            p.setPen(Qt.NoPen)
            p.setBrush(self._kolor_cieczy(zbiornik.temperatura))
            p.drawRect(x + 3, y_start, w - 6, max(1, h_cieczy - 2))

        # 2. Obrys zbiornika
        p.setPen(QPen(Qt.white, 3))
        p.setBrush(Qt.NoBrush)
        p.drawRect(x, y, w, h)

        # 3. Etykieta (nazwa, %, temperatura)
        p.setPen(Qt.white)
        p.drawText(x, y - 10, zbiornik.nazwa)
        procent = int(zbiornik.poziom * 100)
        p.drawText(x + 12, y + h + 20, f"{procent}%  ,  {zbiornik.temperatura:.1f} °C")

    def _rysuj_rure(self, p: QPainter, punkty, czy_plynie: bool):
        path = QPainterPath()
        path.moveTo(QPointF(punkty[0][0], punkty[0][1]))
        for px, py in punkty[1:]:
            path.lineTo(QPointF(px, py))

        # Obudowa rury
        p.setPen(QPen(QColor("#6F6D6D"), 12, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)

        # Ciecz w środku, gdy płynie
        if czy_plynie:
            p.setPen(QPen(QColor(0, 190, 255), 6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.drawPath(path)

    def _rysuj_znacznik(self, p: QPainter, x: int, y: int, tekst: str, aktywny: bool):
        kolor = QColor("#2ecc71") if aktywny else QColor("#c0392b")
        p.setPen(QPen(Qt.white, 2))
        p.setBrush(kolor)
        p.drawEllipse(x - 18, y - 18, 36, 36)
        p.setPen(Qt.white)
        p.drawText(x - 8, y + 5, tekst)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#250066"))

        # Pozycje zbiorników
        z1_x, z1_y = 90, 120
        z2_x, z2_y = 380, 120
        z3_x, z3_y = 670, 120
        w, h = 110, 170

        # 1. Rury (pod spodem)
        # Z2 -> Z1 (chłodzenie przez P1 i V2)
        self._rysuj_rure(
            p,
            [(z2_x + w // 2, z2_y), (z2_x + w // 2, 60), (z1_x + w // 2, 60), (z1_x + w // 2, z1_y)],
            self.symulacja.przeplyw_z2_z1,
        )
        # Z1 -> Z3 (odpływ grawitacyjny przez V1)
        self._rysuj_rure(
            p,
            [(z1_x + w // 2, z1_y + h), (z1_x + w // 2, 360), (z3_x + w // 2, 360), (z3_x + w // 2, z3_y + h)],
            self.symulacja.przeplyw_z1_z3,
        )
        # Z3 -> Z2 (powrót przez P2)
        self._rysuj_rure(
            p,
            [(z3_x, z3_y + h // 2), (z2_x + w, z2_y + h // 2)],
            self.symulacja.przeplyw_z3_z2,
        )

        # 2. Zbiorniki
        self._rysuj_zbiornik(p, z1_x, z1_y, w, h, self.symulacja.z1)
        self._rysuj_zbiornik(p, z2_x, z2_y, w, h, self.symulacja.z2)
        self._rysuj_zbiornik(p, z3_x, z3_y, w, h, self.symulacja.z3)

        # 3. Pompy i zawory (na rurach)
        self._rysuj_znacznik(p, 290, 60, "P1", self.symulacja.p1.wlaczona)
        self._rysuj_znacznik(p, 210, 60, "V1", self.symulacja.v1.otwarty)
        self._rysuj_znacznik(p, 435, 360, "V2", self.symulacja.v2.otwarty)
        self._rysuj_znacznik(p, 580, z2_y + h // 2, "P2", self.symulacja.p2.wlaczona)


class OknoGlowne(QWidget):
    """Główne okno aplikacji z panelem sterowania."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Symulacja układu chłodzenia")
        self.resize(900, 560)

        self.symulacja = SymulacjaChlodzenia()
        self.uruchomiona = False

        self.timer = QTimer()
        self.timer.timeout.connect(self.krok_symulacji)

        self._zbuduj_interfejs()

    def _zbuduj_interfejs(self):
        glowny = QVBoxLayout()

        # Wizualizacja
        self.panel_wiz = MojeOkno(self.symulacja)
        glowny.addWidget(self.panel_wiz)

        # Pasek stanu (czas i tryb)
        self.lbl_stan = QLabel("Stan: STOP  |  Tryb: RĘCZNY  |  Czas: 0.0 s")
        self.lbl_stan.setAlignment(Qt.AlignCenter)
        glowny.addWidget(self.lbl_stan)

        # Przyciski sterowania
        przyciski = QHBoxLayout()

        self.btn_start = QPushButton("Start / Stop")
        self.btn_start.clicked.connect(self.przelacz_symulacje)
        przyciski.addWidget(self.btn_start)

        self.btn_auto = QPushButton("Tryb: RĘCZNY")
        self.btn_auto.clicked.connect(self.przelacz_tryb)
        przyciski.addWidget(self.btn_auto)

        self.btn_p1 = QPushButton("Pompa P1")
        self.btn_p1.clicked.connect(self.symulacja.p1.przelacz)
        przyciski.addWidget(self.btn_p1)

        self.btn_p2 = QPushButton("Pompa P2")
        self.btn_p2.clicked.connect(self.symulacja.p2.przelacz)
        przyciski.addWidget(self.btn_p2)

        self.btn_v1 = QPushButton("Zawór V1")
        self.btn_v1.clicked.connect(self.symulacja.v1.przelacz)
        przyciski.addWidget(self.btn_v1)

        self.btn_v2 = QPushButton("Zawór V2")
        self.btn_v2.clicked.connect(self.symulacja.v2.przelacz)
        przyciski.addWidget(self.btn_v2)

        glowny.addLayout(przyciski)

        # Suwak mocy grzałki
        grzalka_layout = QHBoxLayout()
        self.lbl_grzalka = QLabel(f"Moc grzałki Z1: {int(self.symulacja.moc_grzalki)} W")
        self.suwak_grzalka = QSlider(Qt.Horizontal)
        self.suwak_grzalka.setRange(0, 30000)
        self.suwak_grzalka.setValue(int(self.symulacja.moc_grzalki))
        self.suwak_grzalka.valueChanged.connect(self.zmien_moc_grzalki)
        grzalka_layout.addWidget(self.lbl_grzalka)
        grzalka_layout.addWidget(self.suwak_grzalka)
        glowny.addLayout(grzalka_layout)

        self.setLayout(glowny)

    def przelacz_symulacje(self):
        if self.uruchomiona:
            self.timer.stop()
            self.uruchomiona = False
        else:
            self.timer.start(100)  # co 100 ms
            self.uruchomiona = True
        self._odswiez_etykiete()

    def przelacz_tryb(self):
        self.symulacja.tryb_auto = not self.symulacja.tryb_auto
        if self.symulacja.tryb_auto:
            self.btn_auto.setText("Tryb: AUTO")
        else:
            self.btn_auto.setText("Tryb: RĘCZNY")
        self._odswiez_etykiete()

    def zmien_moc_grzalki(self, wartosc):
        self.symulacja.moc_grzalki = float(wartosc)
        self.lbl_grzalka.setText(f"Moc grzałki Z1: {wartosc} W")

    def _odswiez_etykiete(self):
        stan = "URUCHOMIONO" if self.uruchomiona else "STOP"
        tryb = "AUTO" if self.symulacja.tryb_auto else "RĘCZNY"
        self.lbl_stan.setText(f"Stan: {stan}  |  Tryb: {tryb}  |  Czas: {self.symulacja.czas:.1f} s")

    def krok_symulacji(self):
        self.symulacja.krok(dt=0.1)
        self._odswiez_etykiete()
        self.panel_wiz.update()