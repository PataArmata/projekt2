from model.element import ElementInstalacji
from model.zbiornik import Zbiornik

class Pompa(ElementInstalacji):
    """Reprezentuje pompę, która wymusza przepływ cieczy między zbiornikami"""

    def __init__(self, nazwa: str, wydajnosc_max: float = 5.0):
        super().__init__(nazwa)
        self._wydajnosc_max = max(0.0, float(wydajnosc_max))
        self._wlaczona = False
        self._czy_sychobieg = False


    @property
    def wydajnosc_max(self) -> float:
        return self._wydajnosc_max

    @property
    def wlaczona(self) -> bool:
        return self._wlaczona

    @property
    def czy_suchobieg(self) -> bool:
        """Informuje, czy pompa pracuje przy pustym zbiorniku źródłowym"""
        return self._czy_suchobieg

    def wlacz(self) -> None:
        """Włącza pompę."""
        self._wlaczona = True

    def wylacz(self) -> None:
        """Wyłącza pompę"""
        self._wlaczona = False
        self._czy_suchobieg = False

    def przelacz(self) -> None:
        """Zmienia stan pompy na przeciwny."""
        if self._wlaczona:
            self.wylacz()
        else:
            self.wlacz()

    def oblicz_przeplyw(self, zbiornik_zrodlowy: Zbiornik) -> float:
        """Zwraca aktualny wydatek pompy. Jeśli zbiornik źródłowy jest pusty, sygnalizuje suchobieg i zwraca 0."""
        if not self._wlaczona:
            self._czy_suchobieg = False
            return 0.0

        if zbiornik_zrodlowy.czy_pusty:
            self._czy_suchobieg = True
            return 0.0

        self._czy_suchobieg = False
        return self._wydajnosc_max

