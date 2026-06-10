# tests/test_carrito.py
import pytest
from app.carrito import Carrito


# ── Tarea 1.1 ──────────────────────────────────────────────────────────────────
# Tests del módulo Carrito usando la fixture carrito_vacio definida en conftest.py
# Todos siguen el patrón AAA: Arrange → Act → Assert
# ───────────────────────────────────────────────────────────────────────────────


def test_carrito_vacio_al_iniciar(carrito_vacio):
    """(b) Un carrito recién creado debe tener 0 ítems."""
    # Arrange — proporcionado por la fixture
    # Act — no se realiza ninguna acción
    # Assert
    assert carrito_vacio.cantidad() == 0


def test_agregar_producto_incrementa_cantidad(carrito_vacio, productos_muestra):
    """(a) Agregar 1 producto debe incrementar cantidad() a 1."""
    # Arrange
    laptop = productos_muestra[0]
    # Act
    carrito_vacio.agregar(laptop["nombre"], laptop["precio"])
    # Assert
    assert carrito_vacio.cantidad() == 1


def test_total_suma_precios_correctamente(carrito_vacio, productos_muestra):
    """(c) El total debe ser la suma exacta de los precios agregados."""
    # Arrange
    laptop  = productos_muestra[0]   # 800
    monitor = productos_muestra[1]   # 300
    # Act
    carrito_vacio.agregar(laptop["nombre"],  laptop["precio"])
    carrito_vacio.agregar(monitor["nombre"], monitor["precio"])
    # Assert
    assert carrito_vacio.total() == pytest.approx(1100.0)


def test_agregar_producto_duplicado_incrementa_cantidad(carrito_vacio, productos_muestra):
    """(d) Agregar el mismo SKU dos veces debe resultar en cantidad == 2."""
    # Arrange
    laptop = productos_muestra[0]
    # Act
    carrito_vacio.agregar(laptop["nombre"], laptop["precio"])
    carrito_vacio.agregar(laptop["nombre"], laptop["precio"])
    # Assert
    assert carrito_vacio.cantidad() == 2


def test_vaciar_deja_carrito_en_cero(carrito_vacio, productos_muestra):
    """(e) Después de vaciar(), cantidad() debe retornar 0."""
    # Arrange
    for p in productos_muestra:
        carrito_vacio.agregar(p["nombre"], p["precio"])
    assert carrito_vacio.cantidad() == 3   # pre-condición
    # Act
    carrito_vacio.vaciar()
    # Assert
    assert carrito_vacio.cantidad() == 0


# ── Tests adicionales (casos borde) para elevar cobertura ──────────────────────


def test_agregar_precio_negativo_lanza_error(carrito_vacio):
    """Precio negativo debe lanzar ValueError."""
    with pytest.raises(ValueError, match="El precio no puede ser negativo"):
        carrito_vacio.agregar("Producto Malo", -10)


def test_total_carrito_vacio_es_cero(carrito_vacio):
    """El total de un carrito vacío debe ser 0."""
    assert carrito_vacio.total() == pytest.approx(0.0)


def test_agregar_precio_cero_es_valido(carrito_vacio):
    """Un producto gratuito (precio == 0) debe poder agregarse."""
    carrito_vacio.agregar("Muestra Gratuita", 0)
    assert carrito_vacio.cantidad() == 1
    assert carrito_vacio.total() == pytest.approx(0.0)
