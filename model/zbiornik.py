from model.element import ElementInstalacji

class Zbiornik(ElementInstalacji):
    """Reprezentuje zbiornik na ciecz z możliwością zmiany temperatury i objętości"""

    CIEPLO_WLASCIWE_WODY = 4186.0 #jednostka: J, kg*K
    GESTOSC_WODY = 1.0 #jednostka: kg/l

    def __init__(
            self,
            nazwa: str,
            pojemnosc: float = 100.0,
            pole_przekroju: float = 1.0,
            objetosc_poczatek: float = 0.0,
            temp_poczatek: float = 20.0,
    ):
        super().__init__(nazwa)
        self._pojemnosc = max(0.1, float(pojemnosc))
        self._pole_przekroju = max(0.01, float(pole_przekroju))
        self._objetosc = 0.0
        self._temperatura = float(temp_poczatek)
        self.objetosc = objetosc_poczatek

    @property
    def pojemnosc(self) -> float:
        return self._pojemnosc

    @property
    def objetosc(self) -> float:
        return self._objetosc

    @objetosc.setter
    def objetosc(self, wartosc: float) -> None:
        self._objetosc = max(0.0, min(self._pojemnosc, float(wartosc)))

    @property
    def poziom(self) -> float:
        """Zwraca poziom napełnienia jako ułamek z zakresu 0.0 - 1.0."""
        return self._objetosc / self._pojemnosc

    @property
    def wysokosc_slupa(self) -> float:
        """Zwraca wysokość słupa cieczy [m] (potrzebna do prawa Torricellego)."""
        # Przeliczenie litrów na m^3: V_m3 = objetosc / 1000
        return (self._objetosc / 1000.0) / self._pole_przekroju

    @property
    def temperatura(self) -> float:
        return self._temperatura

    @property
    def czy_pusty(self) -> bool:
        return self._objetosc <= 0.05

    @property
    def czy_pelny(self) -> bool:
        return self._objetosc >= self._pojemnosc - 0.05

    def dodaj_ciecz(self, ilosc: float, temp_doplywu: float = None) -> float:
        """Dodaje ciecz do zbiornika z uwzględnieniem mieszania temperatur, zwraca faktycznie dodaną objętość w litrach. """
        if ilosc <= 0:
            return 0.0

        wolne = self._pojemnosc - self._objetosc
        dodano = min(ilosc, wolne)

        if dodano > 0 and temp_doplywu is not None:
            m1 = self._objetosc * self.GESTOSC_WODY
            m2 = dodano * self.GESTOSC_WODY
            self._temperatura = (m1 * self._temperatura + m2 * temp_doplywu) / (m1 + m2)

        self._objetosc += dodano
        return dodano

    def usun_ciecz(self, ilosc: float) -> float:
        """Usuwa ciecz ze zbiornika (nie schodzi poniżej 0), zwraca faktycznie usuniętą objętość w litrach. """
        if ilosc <= 0:
            return 0.0

        usunieto = min(ilosc, self._objetosc)
        self._objetosc -= usunieto
        return usunieto

    def aktualizuj_temperature(
        self,
        dt: float,
        moc_grzalki: float = 0.0,
        temp_otoczenia: float = 20.0,
        wsp_strat: float = 50.0,
    ) -> None:
        """Aktualizuje temperaturę cieczy na podstawie bilansu cieplnego:
        m * c * dT/dt = P_grzalki - a * (T - T_otoczenia) """
        if self.czy_pusty or dt <= 0:
            return

        masa = self._objetosc * self.GESTOSC_WODY
        straty = wsp_strat * (self._temperatura - temp_otoczenia)
        dT = ((moc_grzalki - straty) / (masa * self.CIEPLO_WLASCIWE_WODY)) * dt
        self._temperatura += dT