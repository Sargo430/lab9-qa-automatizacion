# features/steps/carrito_steps.py
from behave import given, when, then
from app.carrito import Carrito
from app.descuentos import calcular_descuento


# ── Background / Given ─────────────────────────────────────────────────────────

@given('tengo un carrito vacío')
def step_carrito_vacio(context):
    """Inicializa el carrito en el contexto del escenario."""
    context.carrito = Carrito()
    context.error = None


# ── When ───────────────────────────────────────────────────────────────────────

@when('agrego el producto "{nombre}" con precio {precio:d} y cantidad {cantidad:d}')
def step_agregar_producto(context, nombre, precio, cantidad):
    for _ in range(cantidad):
        context.carrito.agregar(nombre, precio)


@given('agrego el producto "{nombre}" con precio {precio:d} y cantidad {cantidad:d}')
def step_dado_agregar_producto(context, nombre, precio, cantidad):
    """Alias Given para el paso de preparación del escenario Vaciar."""
    step_agregar_producto(context, nombre, precio, cantidad)


@when('vacío el carrito')
def step_vaciar_carrito(context):
    context.carrito.vaciar()


@when('aplico el código de descuento "{codigo}"')
def step_aplicar_descuento(context, codigo):
    """Calcula el total con descuento y lo guarda en el contexto."""
    context.total_con_descuento = calcular_descuento(
        context.carrito.total(), codigo
    )


@when('intento agregar el producto "{nombre}" con precio {precio:d} y cantidad {cantidad:d}')
def step_intentar_agregar_precio_negativo(context, nombre, precio, cantidad):
    """Intenta agregar un producto con precio inválido y captura el error."""
    try:
        for _ in range(cantidad):
            context.carrito.agregar(nombre, precio)
        context.error = None
    except ValueError as exc:
        context.error = exc


# ── Then ───────────────────────────────────────────────────────────────────────

@then('el carrito tiene {n:d} artículo')
def step_carrito_tiene_un_articulo(context, n):
    assert context.carrito.cantidad() == n, (
        f"Se esperaban {n} artículo(s), pero hay {context.carrito.cantidad()}"
    )


@then('el carrito tiene {n:d} artículos')
def step_carrito_tiene_articulos(context, n):
    assert context.carrito.cantidad() == n, (
        f"Se esperaban {n} artículo(s), pero hay {context.carrito.cantidad()}"
    )


@then('el total del carrito es {esperado:d}')
def step_total_carrito(context, esperado):
    assert context.carrito.total() == esperado, (
        f"Total esperado: {esperado}, obtenido: {context.carrito.total()}"
    )


@then('el total con descuento es {esperado:d}')
def step_total_con_descuento(context, esperado):
    assert context.total_con_descuento == esperado, (
        f"Total con descuento esperado: {esperado}, "
        f"obtenido: {context.total_con_descuento}"
    )


@then('se lanza un error de precio inválido')
def step_error_precio_invalido(context):
    assert context.error is not None, "Se esperaba un ValueError pero no se lanzó ninguno"
    assert isinstance(context.error, ValueError), (
        f"Se esperaba ValueError, se obtuvo {type(context.error)}"
    )
