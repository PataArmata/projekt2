import pytest
from model.zbiornik import Zbiornik
from model.pompa import Pompa
from model.zawor import Zawor


def test_zbiornik_nie_przekracza_granic():
    # Arrange (przygotowanie danych)
    z = Zbiornik("Z1", pojemnosc=100.0, objetosc_poczatek=90.0)

    # Act (działanie) 
    # próbujemy dolać 50 litrów, a powinno wejść tylko 10
    dodano = z.dodaj_ciecz(50.0)

    # Assert (sprawdzenie)
    assert dodano == 10.0
    assert z.objetosc == 100.0
    assert z.czy_pelny is True

    # próbujemy odlać więcej niż jest w zbiorniku
    usunieto = z.usun_ciecz(150.0)
    assert usunieto == 100.0
    assert z.objetosc == 0.0
    assert z.czy_pusty is True


def test_zbiornik_mieszanie_temperatur():
    # 50 l wody 80°C + 50 l wody 20°C powinno dać dokładnie 50°C
    z = Zbiornik("Z1", pojemnosc=100.0, objetosc_poczatek=50.0, temp_poczatek=80.0)
    z.dodaj_ciecz(50.0, temp_doplywu=20.0)
    assert z.temperatura == pytest.approx(50.0)


def test_zbiornik_grzanie():
    z = Zbiornik("Z1", pojemnosc=100.0, objetosc_poczatek=50.0, temp_poczatek=20.0)
    # Grzejemy grzałką 10 000 W przez 10 sekund
    z.aktualizuj_temperature(dt=10.0, moc_grzalki=10000.0, temp_otoczenia=20.0, wsp_strat=0.0)
    assert z.temperatura > 20.0


def test_pompa_suchobieg():
    pusty_zbiornik = Zbiornik("Z2", pojemnosc=100.0, objetosc_poczatek=0.0)
    pompa = Pompa("P1", wydajnosc_max=5.0)

    # Wyłączona pompa nie ma przepływu ani suchobiegu
    assert pompa.oblicz_przeplyw(pusty_zbiornik) == 0.0
    assert pompa.czy_suchobieg is False

    # Włączona przy pustym zbiorniku -> spodziewamy sie przepływu 0 i flagi suchobiegu True
    pompa.wlacz()
    assert pompa.oblicz_przeplyw(pusty_zbiornik) == 0.0
    assert pompa.czy_suchobieg is True


def test_pompa_dziala_gdy_jest_woda():
    pelny_zbiornik = Zbiornik("Z2", pojemnosc=100.0, objetosc_poczatek=50.0)
    pompa = Pompa("P1", wydajnosc_max=5.0)
    pompa.wlacz()

    assert pompa.oblicz_przeplyw(pelny_zbiornik) == 5.0
    assert pompa.czy_suchobieg is False


def test_zawor_przelaczanie():
    zawor = Zawor("V1", otwarty=False)
    assert zawor.otwarty is False

    zawor.otworz()
    assert zawor.otwarty is True

    zawor.przelacz()
    assert zawor.otwarty is False