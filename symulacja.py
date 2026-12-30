import math
from model.zbiornik import Zbiornik
from model.pompa import Pompa
from model.zawor import Zawor

class SymulacjaChlodzenia:
    """Łączy elementy instalacji i wykonuje obliczenia fizyczne w krokach czasowych."""

    def __init__(self):
        # 3 zbiorniki układu chłodzenia
        self.z1 = Zbiornik("Z1_Reaktor", pojemnosc=100.0, pole_przekroju=1.0,
                           objetosc_poczatek=60.0, temp_poczatek=40.0)
        self.z2 = Zbiornik("Z2_Bufor_Chlodny", pojemnosc=100.0, pole_przekroju=1.0,
                           objetosc_poczatek=80.0, temp_poczatek=18.0)
        self.z3 = Zbiornik("Z3_Zrzutowy", pojemnosc=100.0, pole_przekroju=1.0,
                           objetosc_poczatek=20.0, temp_poczatek=25.0)

        # Pompy i zawory
        self.p1 = Pompa("P1_Chlodzaca", wydajnosc_max=4.0)   # Z2 -> Z1
        self.p2 = Pompa("P2_Powrotna", wydajnosc_max=4.0)    # Z3 -> Z2
        self.v1 = Zawor("V1_Doplyw", k_przeplywu=18.0, otwarty = False)  # Z2 -> Z1 (góra)
        self.v2 = Zawor("V2_Odplyw", k_przeplywu=18.0, otwarty = False)  # Z1 -> Z3 (dół)

        # Parametry procesu
        self.czas = 0.0
        self.moc_grzalki = 15000.0     # W (grzałka w Z1)
        self.temp_otoczenia = 20.0     # stopnie C
        self.tryb_auto = False

        # Flagi przepływu w rurach
        self.przeplyw_z2_z1 = False
        self.przeplyw_z1_z3 = False
        self.przeplyw_z3_z2 = False

    def _sterowanie_automatyczne(self) -> None:
        """Regulator dwustanowy z histerezą dla trybu AUTO"""
        # Chłodzenie reaktora Z1 (histereza 45 - 65 stopni C)
        
        if self.z1.temperatura >= 65.0:
            self.v2.otworz()
            self.p1.wlacz()
            self.v1.otworz()
        elif self.z1.temperatura <= 45.0:
            self.p1.wylacz()
            self.v2.zamknij()
            self.v1.zamknij()

        # Pompa powrotna P2 pilnuje poziomu w Z3 (histereza 15% - 60%)
        if self.z3.poziom >= 0.60 and not self.z2.czy_pelny:
            self.p2.wlacz()
        elif self.z3.poziom <= 0.15 or self.z2.czy_pelny:
            self.p2.wylacz()

    def krok(self, dt: float = 0.1) -> None:
        """Wykonuje jeden krok symulacji o czasie dt [s]."""
        if dt <= 0:
            return

        if self.tryb_auto:
            self._sterowanie_automatyczne()

        # 1. Przepływ wymuszony Z2 -> Z1 (pompa P1 + zawór V2)
        self.przeplyw_z2_z1 = False
        if self.v1.otwarty:
            q_21 = self.p1.oblicz_przeplyw(self.z2)
            if q_21 > 0 and not self.z1.czy_pelny:
                ilosc = self.z2.usun_ciecz(q_21 * dt)
                self.z1.dodaj_ciecz(ilosc, temp_doplywu=self.z2.temperatura)
                self.przeplyw_z2_z1 = ilosc > 0
        else:
            # Jeśli zawór zamknięty, sprawdzamy tylko ewentualny suchobieg
            self.p1.oblicz_przeplyw(self.z2)

        # 2. Przepływ grawitacyjny Z1 -> Z3
        self.przeplyw_z1_z3 = False
        if self.v2.otwarty and not self.z1.czy_pusty and not self.z3.czy_pelny:
            q_13 = self.v2.k_przeplywu * math.sqrt(self.z1.wysokosc_slupa)
            ilosc = self.z1.usun_ciecz(q_13 * dt)
            self.z3.dodaj_ciecz(ilosc, temp_doplywu=self.z1.temperatura)
            self.przeplyw_z1_z3 = ilosc > 0

        # 3. Przepływ powrotny Z3 -> Z2
        self.przeplyw_z3_z2 = False
        q_32 = self.p2.oblicz_przeplyw(self.z3)
        if q_32 > 0 and not self.z2.czy_pelny:
            ilosc = self.z3.usun_ciecz(q_32 * dt)
            self.z2.dodaj_ciecz(ilosc, temp_doplywu=self.z3.temperatura)
            self.przeplyw_z3_z2 = ilosc > 0

        # 4. Aktualizacja temperatur (bilans cieplny)
        self.z1.aktualizuj_temperature(dt, moc_grzalki=self.moc_grzalki,
                                       temp_otoczenia=self.temp_otoczenia, wsp_strat=80.0)
        self.z2.aktualizuj_temperature(dt, moc_grzalki=0.0,
                                       temp_otoczenia=15.0, wsp_strat=350.0)  # chłodnica
        self.z3.aktualizuj_temperature(dt, moc_grzalki=0.0,
                                       temp_otoczenia=self.temp_otoczenia, wsp_strat=60.0)

        self.czas += dt

    def reset(self) -> None:
        """Przywraca stan początkowy symulacji."""
        self.__init__()
