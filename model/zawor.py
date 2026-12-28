from model.element import ElementInstalacji


class Zawor(ElementInstalacji):
    """Reprezentuje dwustanowy zawór odcinający (otwarty/zamknięty)."""

    def __init__(self, nazwa: str, k_przeplywu: float = 10.0, otwarty: bool = False):
        super().__init__(nazwa)
        self._k_przeplywu = max(0.0, float(k_przeplywu))
        self._otwarty = bool(otwarty)

    @property
    def otwarty(self) -> bool:
        return self._otwarty

    @property
    def k_przeplywu(self) -> float:
        return self._k_przeplywu

    def otworz(self) -> None:
        """Otwiera zawór."""
        self._otwarty = True

    def zamknij(self) -> None:
        """Zamyka zawór."""
        self._otwarty = False

    def przelacz(self) -> None:
        """Zmienia stan zaworu na przeciwny."""
        self._otwarty = not self._otwarty