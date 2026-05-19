"""Funciones puras para construir y transformar productos.

El modulo evita mutar productos existentes: cada cambio devuelve un nuevo
diccionario. Esto permite explicar el inventario como un flujo de datos.
"""

from typing import Any, Dict

Producto = Dict[str, Any]


def crear_producto(
    id_producto: int,
    nombre: str,
    precio: float,
    stock: int,
    categoria: str,
    ventas_totales: int = 0,
) -> Producto:
    return {
        "id": int(id_producto),
        "nombre": nombre.strip(),
        "precio": round(float(precio), 2),
        "stock": int(stock),
        "categoria": categoria.strip() or "General",
        "ventas_totales": int(ventas_totales),
    }


def normalizar_producto(datos: Producto) -> Producto:
    return crear_producto(
        datos.get("id", 0),
        datos.get("nombre", "Producto sin nombre"),
        datos.get("precio", 0),
        datos.get("stock", 0),
        datos.get("categoria", "General"),
        datos.get("ventas_totales", 0),
    )


def actualizar_producto(producto: Producto, cambios: Producto) -> Producto:
    datos = {**producto, **cambios}
    return normalizar_producto(datos)


def descontar_stock(producto: Producto, cantidad: int) -> Producto:
    cantidad = int(cantidad)
    return {
        **producto,
        "stock": producto["stock"] - cantidad,
        "ventas_totales": producto["ventas_totales"] + cantidad,
    }


def valor_en_stock(producto: Producto) -> float:
    return round(producto["precio"] * producto["stock"], 2)


def estado_producto(producto: Producto) -> str:
    if producto["stock"] <= 0:
        return "Agotado"
    if producto["stock"] < 5:
        return "Critico"
    if producto["ventas_totales"] >= 50:
        return "Alta demanda"
    return "Disponible"


def recomendacion_producto(producto: Producto) -> str:
    estado = estado_producto(producto)
    if estado == "Agotado":
        return "Reponer de inmediato"
    if estado == "Critico":
        return "Programar reposicion"
    if producto["ventas_totales"] == 0:
        return "Evaluar promocion"
    if estado == "Alta demanda":
        return "Mantener stock alto"
    return "Operacion estable"
