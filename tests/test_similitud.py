"""Pruebas locales de 5.3. Ejecuta python -m pytest -q tests/test_similitud.py."""

import pytest

from experiments.similitud import similitud_coseno


@pytest.mark.parametrize(
    "a, b, esperado",
    [
        ([3.0, 4.0], [3.0, 4.0], 1.0),     # Iguales
        ([1.0, 2.0], [3.0, 6.0], 1.0),     # Misma dirección, distinta longitud
        ([1.0, 0.0], [0.0, 1.0], 0.0),     # Perpendiculares
        ([1.0, 0.0], [-1.0, 0.0], -1.0),   # Opuestos
        ([3.0, 4.0], [1.0, 0.0], 0.6),     # Ejemplo calculado a mano
    ],
)
def test_similitud_coseno(a, b, esperado):
    assert similitud_coseno(a, b) == pytest.approx(esperado)
    assert similitud_coseno(b, a) == pytest.approx(esperado)


@pytest.mark.parametrize(
    "a, b",
    [
        ([1.0, 2.0], [1.0]),              # Dimensiones incompatibles
        ([0.0, 0.0], [1.0, 0.0]),         # Norma cero en el primer vector
        ([1.0, 0.0], [0.0, 0.0]),         # Norma cero en el segundo
        ([], []),                          # Sin componentes
    ],
)
def test_vectores_invalidos(a, b):
    with pytest.raises(ValueError):
        similitud_coseno(a, b)
