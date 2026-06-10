# app/descuentos.py — CORREGIDO (Fix #1 y Fix #2)
CODIGOS_DESCUENTO = {
    "PROMO10": 0.10,
    "PROMO20": 0.20,
}

def calcular_descuento(total: float, codigo: str) -> float:
    """
    Calcula el total con descuento aplicado.
    Raises ValueError si total es negativo.
    """
    # FIX BUG 1: Validación de total negativo agregada
    if total < 0:
        raise ValueError("El total no puede ser negativo")
    porcentaje = CODIGOS_DESCUENTO.get(codigo, 0)
    # FIX BUG 2: Fórmula corregida — se resta el descuento del total
    return total - (total * porcentaje)
