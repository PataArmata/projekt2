import pytest
from model.symulacja import SymulacjaChlodzenia

def test_poczatkowy_brak_przeplywu():
    sym = SymulacjaChlodzenia()
    sym.krok(dt=0.5)

    assert sym.przeplyw_z2_z1 is False
    assert sym.przeplyw_z1_z3 is False
    assert sym.przeplyw_z3_z2 is False
    assert sym.czas == pytest.approx(0.5)

def test_przeplyw_wymuszony_z2_do_z1():
    sym = SymulacjaChlodzenia()
    v1_start = sym.z1.objetosc
    v2_start = sym.z2.objetosc

    # Otwieramy zawór V1 i włączamy pompę P1
    sym.v1.otworz()
    sym.p1.wlacz()
    sym.krok(dt=1.0)

    assert sym.przeplyw_z2_z1 is True
    assert sym.z1.objetosc > v1_start
    assert sym.z2.objetosc < v2_start


def test_przeplyw_grawitacyjny_z1_do_z3():
    sym = SymulacjaChlodzenia()
    v1_start = sym.z1.objetosc
    v3_start = sym.z3.objetosc

    # Otwieramy zawór odpływowy V2 (woda leci grawitacyjnie do Z3)
    sym.v2.otworz()
    sym.krok(dt=1.0)

    assert sym.przeplyw_z1_z3 is True
    assert sym.z1.objetosc < v1_start
    assert sym.z3.objetosc > v3_start


def test_tryb_auto_wlacza_chlodzenie_przy_wysokiej_temp():
    sym = SymulacjaChlodzenia()
    sym.tryb_auto = True
    # Sztucznie podnosimy temperaturę Z1 powyżej progu 65 °C
    sym.z1._temperatura = 70.0
    sym.krok(dt=0.1)

    assert sym.p1.wlaczona is True
    assert sym.v2.otwarty is True
    assert sym.v1.otwarty is True


def test_reset_przywraca_stan_poczatkowy():
    sym = SymulacjaChlodzenia()
    sym.p1.wlacz()
    sym.v2.otworz()
    sym.krok(dt=2.0)

    sym.reset()

    assert sym.czas == 0.0
    assert sym.p1.wlaczona is False
    assert sym.v2.otwarty is False    