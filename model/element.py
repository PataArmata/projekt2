class ElementInstalacji:
    """Klasa bazowa dla wszystkich elementów instalacji. """

    def __init__(self, nazwa: str):
        self._nazwa = nazwa

    @property
    def nazwa(self) -> str:
        """Zwraca nazwę identyfikującą element""" 
        return self._nazwa   