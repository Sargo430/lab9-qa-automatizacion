# tests/test_descuentos.py
import pytest
from app.descuentos import calcular_descuento


# ── Tarea 1.2 ──────────────────────────────────────────────────────────────────
# Tests parametrizados del módulo Descuentos.
# Los bugs en la versión original son:
#   BUG-LAB9-001 → BUG 1: Falta validación de total negativo
#   BUG-LAB9-002 → BUG 2: Fórmula incorrecta — retorna (total * porcentaje)
#                          en lugar de (total - total * porcentaje)
#                          Ej: calcular_descuento(100, 'PROMO10') devuelve 10.0
#                          en vez de 90.0
# ───────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize('total, codigo, esperado', [
    (100,  'PROMO10',  90.0),   # 10 % de descuento sobre 100
    (200,  'PROMO20', 160.0),   # 20 % de descuento sobre 200
    (500,  'PROMO10', 450.0),   # 10 % sobre total alto
    (0,    'PROMO10',   0.0),   # borde: total cero
    (100,  'INVALIDO', 100.0),  # código inexistente → sin descuento
    (100,  '',         100.0),  # borde: código vacío → sin descuento
])
def test_calcular_descuento(total, codigo, esperado):
    resultado = calcular_descuento(total, codigo)
    assert resultado == pytest.approx(esperado), \
        f'Para total={total}, codigo={codigo!r}: esperado={esperado}, obtenido={resultado}'


def test_descuento_no_acepta_total_negativo():
    with pytest.raises(ValueError, match='El total no puede ser negativo'):
        calcular_descuento(-50, 'PROMO10')


# ── Tests adicionales para cobertura ≥ 90 % ────────────────────────────────────


def test_descuento_total_float(carrito_vacio=None):
    """Verifica que funciona con totales de punto flotante."""
    resultado = calcular_descuento(99.99, 'PROMO10')
    assert resultado == pytest.approx(89.991)


def test_descuento_promo20_borde_cero():
    """Total cero con PROMO20 debe retornar 0."""
    assert calcular_descuento(0, 'PROMO20') == pytest.approx(0.0)
