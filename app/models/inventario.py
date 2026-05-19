"""Nucleo funcional del inventario.

Todas las funciones reciben datos y devuelven datos nuevos. Las rutas de Flask
se encargan de los efectos externos como leer formularios, guardar JSON y
mostrar mensajes.
"""

from functools import reduce
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .producto import (
    Producto,
    actualizar_producto,
    crear_producto,
    descontar_stock,
    estado_producto,
    normalizar_producto,
    recomendacion_producto,
    valor_en_stock,
)
from .venta import crear_venta

Productos = Iterable[Producto]


def normalizar_productos(productos: Productos) -> List[Producto]:
    return [normalizar_producto(producto) for producto in productos]


def siguiente_id(productos: Productos) -> int:
    ids = [producto["id"] for producto in productos]
    return max(ids, default=0) + 1


def buscar_producto(productos: Productos, id_producto: int) -> Optional[Producto]:
    return next(
        (producto for producto in productos if producto["id"] == int(id_producto)),
        None,
    )


def agregar_producto(productos: Productos, datos: Dict[str, Any]) -> List[Producto]:
    productos_lista = list(productos)
    nuevo_producto = crear_producto(
        siguiente_id(productos_lista),
        datos["nombre"],
        datos["precio"],
        datos["stock"],
        datos["categoria"],
    )
    return [*productos_lista, nuevo_producto]


def editar_producto(productos: Productos, id_producto: int, cambios: Dict[str, Any]) -> List[Producto]:
    return [
        actualizar_producto(producto, cambios)
        if producto["id"] == int(id_producto)
        else producto
        for producto in productos
    ]


def eliminar_producto(productos: Productos, id_producto: int) -> List[Producto]:
    return [producto for producto in productos if producto["id"] != int(id_producto)]


def registrar_venta(
    productos: Productos,
    id_producto: int,
    cantidad: int,
    fecha: str,
) -> Tuple[bool, List[Producto], Optional[Dict[str, Any]], str]:
    productos_lista = list(productos)
    producto = buscar_producto(productos_lista, id_producto)

    if producto is None:
        return False, productos_lista, None, "Producto no encontrado."

    if cantidad <= 0:
        return False, productos_lista, None, "La cantidad debe ser mayor que cero."

    if cantidad > producto["stock"]:
        return False, productos_lista, None, "Stock insuficiente para completar la venta."

    producto_actualizado = descontar_stock(producto, cantidad)
    productos_actualizados = [
        producto_actualizado if item["id"] == producto_actualizado["id"] else item
        for item in productos_lista
    ]
    venta = crear_venta(producto, cantidad, fecha)

    return True, productos_actualizados, venta, "Venta registrada correctamente."


def filtrar_productos(
    productos: Productos,
    texto: str = "",
    categoria: str = "Todas",
    estado: str = "Todos",
) -> List[Producto]:
    texto_normalizado = texto.strip().lower()

    def coincide(producto: Producto) -> bool:
        coincide_texto = texto_normalizado in producto["nombre"].lower()
        coincide_categoria = categoria == "Todas" or producto["categoria"] == categoria
        coincide_estado = estado == "Todos" or estado_producto(producto) == estado
        return coincide_texto and coincide_categoria and coincide_estado

    return list(filter(coincide, productos))


def categorias_disponibles(productos: Productos) -> List[str]:
    return sorted({producto["categoria"] for producto in productos})


def total_unidades(productos: Productos) -> int:
    return reduce(lambda total, producto: total + producto["stock"], productos, 0)


def total_ventas(productos: Productos) -> int:
    return reduce(lambda total, producto: total + producto["ventas_totales"], productos, 0)


def valor_total_inventario(productos: Productos) -> float:
    return round(
        reduce(lambda total, producto: total + valor_en_stock(producto), productos, 0),
        2,
    )


def productos_bajo_stock(productos: Productos, limite: int = 5) -> List[Producto]:
    return [producto for producto in productos if producto["stock"] < limite]


def producto_mas_vendido(productos: Productos) -> Optional[Producto]:
    productos_lista = list(productos)
    if not productos_lista:
        return None
    return max(productos_lista, key=lambda producto: producto["ventas_totales"])


def top_productos(productos: Productos, limite: int = 5) -> List[Producto]:
    return sorted(
        productos,
        key=lambda producto: producto["ventas_totales"],
        reverse=True,
    )[:limite]


def productos_menos_vendidos(productos: Productos, limite: int = 5) -> List[Producto]:
    return sorted(productos, key=lambda producto: producto["ventas_totales"])[:limite]


def resumen_por_categoria(productos: Productos) -> List[Dict[str, Any]]:
    def acumular(resumen: Dict[str, Dict[str, Any]], producto: Producto) -> Dict[str, Dict[str, Any]]:
        categoria = producto["categoria"]
        actual = resumen.get(
            categoria,
            {"categoria": categoria, "productos": 0, "stock": 0, "ventas": 0, "valor": 0.0},
        )
        return {
            **resumen,
            categoria: {
                **actual,
                "productos": actual["productos"] + 1,
                "stock": actual["stock"] + producto["stock"],
                "ventas": actual["ventas"] + producto["ventas_totales"],
                "valor": round(actual["valor"] + valor_en_stock(producto), 2),
            },
        }

    return sorted(
        reduce(acumular, productos, {}).values(),
        key=lambda item: item["valor"],
        reverse=True,
    )


def preparar_productos(productos: Productos) -> List[Producto]:
    return [
        {
            **producto,
            "estado": estado_producto(producto),
            "recomendacion": recomendacion_producto(producto),
            "valor_stock": valor_en_stock(producto),
            "nivel_stock": min(100, max(6, producto["stock"] * 10)),
            "reposicion_sugerida": max(0, 10 - producto["stock"]),
        }
        for producto in productos
    ]


def resumen_inventario(productos: Productos) -> Dict[str, Any]:
    productos_lista = list(productos)
    return {
        "total_productos": len(productos_lista),
        "stock_total": total_unidades(productos_lista),
        "productos_criticos": len(productos_bajo_stock(productos_lista)),
        "ventas_totales": total_ventas(productos_lista),
        "valor_inventario": valor_total_inventario(productos_lista),
        "mas_vendido": producto_mas_vendido(productos_lista),
    }



