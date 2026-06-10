# tests/test_pagos.py
#
# RESPUESTAS A LAS PREGUNTAS DE LA TAREA 2:
#
# (f) ¿Por qué es incorrecto usar la PasarelaPago real en los tests automáticos?
#     Porque la PasarelaPago real realiza cobros sobre tarjetas o cuentas
#     auténticas cada vez que se ejecuta la suite. Esto implica: costos
#     económicos reales, dependencia de disponibilidad de red/servicio externo
#     (tests no deterministas), efectos secundarios imposibles de revertir
#     automáticamente, y latencia que ralentiza el pipeline CI/CD. Los tests
#     unitarios deben ser rápidos, aislados y repetibles (principio FIRST).
#
# (g) Diferencia entre Stub y Mock:
#     - STUB: test double que devuelve respuestas predefinidas sin verificar
#       cómo fue llamado. Su propósito es controlar las entradas indirectas
#       al SUT (ej: mock_pasarela.cobrar.return_value = {...}).
#     - MOCK: test double que ADEMÁS verifica que fue llamado con los
#       argumentos correctos y el número de veces esperado
#       (ej: mock_pasarela.cobrar.assert_called_once_with(monto=250.0)).
#     En test_pago_exitoso_retorna_txn_id usamos el objeto como STUB, porque
#     solo configuramos su valor de retorno y verificamos el resultado del SUT,
#     sin comprobar cómo se interactuó con la pasarela.
#
import pytest
from unittest.mock import MagicMock, patch
from app.pagos import ProcesadorPago


# ── Fixture ────────────────────────────────────────────────────────────────────

@pytest.fixture
def procesador_con_mock():
    """Fixture que provee ProcesadorPago con pasarela mockeada."""
    mock_pasarela = MagicMock()
    mock_pasarela.cobrar.return_value = {"estado": "ok", "txn_id": "TXN-TEST-001"}
    return ProcesadorPago(pasarela=mock_pasarela), mock_pasarela


# ── Tests ──────────────────────────────────────────────────────────────────────

def test_pago_exitoso_retorna_txn_id(procesador_con_mock):
    """Uso como STUB: solo verifica el resultado devuelto por el SUT."""
    procesador, mock_pasarela = procesador_con_mock
    # Act
    resultado = procesador.procesar(monto=150.0, cliente="ana@mail.com")
    # Assert
    assert resultado["txn_id"] == "TXN-TEST-001"
    assert resultado["estado"] == "ok"


def test_pago_llama_pasarela_con_monto_correcto(procesador_con_mock):
    """Uso como MOCK: verifica que la pasarela fue llamada con el monto exacto."""
    procesador, mock_pasarela = procesador_con_mock
    # Act
    procesador.procesar(monto=250.0, cliente="ana@mail.com")
    # Assert — verificación de comportamiento (MOCK)
    mock_pasarela.cobrar.assert_called_once_with(monto=250.0)


def test_pago_sin_duplicados(procesador_con_mock):
    """Verifica que no se realizan cobros duplicados."""
    procesador, mock_pasarela = procesador_con_mock
    # Act
    procesador.procesar(monto=100.0, cliente="juan@mail.com")
    # Assert
    assert mock_pasarela.cobrar.call_count == 1


def test_pago_falla_cuando_pasarela_lanza_excepcion():
    """Uso de side_effect: simula un fallo de red en la pasarela."""
    mock_pasarela = MagicMock()
    mock_pasarela.cobrar.side_effect = ConnectionError("Pasarela no disponible")
    procesador = ProcesadorPago(pasarela=mock_pasarela)
    # Assert
    with pytest.raises(ConnectionError):
        procesador.procesar(monto=50.0, cliente="luis@mail.com")


# ── Tests adicionales (side_effect extra y casos borde) ───────────────────────

def test_pago_monto_cero_lanza_error(procesador_con_mock):
    """Monto <= 0 debe lanzar ValueError antes de llamar a la pasarela."""
    procesador, mock_pasarela = procesador_con_mock
    with pytest.raises(ValueError, match="El monto debe ser mayor que cero"):
        procesador.procesar(monto=0, cliente="carlos@mail.com")
    # La pasarela NO debe haber sido llamada
    mock_pasarela.cobrar.assert_not_called()


def test_pago_monto_negativo_lanza_error(procesador_con_mock):
    """Monto negativo también debe lanzar ValueError."""
    procesador, mock_pasarela = procesador_con_mock
    with pytest.raises(ValueError):
        procesador.procesar(monto=-100.0, cliente="maria@mail.com")


def test_pago_timeout_pasarela(procesador_con_mock):
    """side_effect adicional: simula un timeout de la pasarela."""
    procesador, mock_pasarela = procesador_con_mock
    mock_pasarela.cobrar.side_effect = TimeoutError("Timeout al conectar con pasarela")
    with pytest.raises(TimeoutError):
        procesador.procesar(monto=75.0, cliente="pedro@mail.com")
