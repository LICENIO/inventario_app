"""Funciones puras para registrar, filtrar y analizar ventas."""

from datetime import date, datetime
from functools import reduce
from typing import Any, Dict, Iterable, List, Optional

Venta = Dict[str, Any]
FECHA_VENTA = "%d/%m/%Y %H:%M"
FECHA_ISO = "%Y-%m-%d"


def crear_venta(producto: Dict[str, Any], cantidad: int, fecha: str) -> Venta:
    cantidad = int(cantidad)
    return {
        "producto_id": producto["id"],
        "producto": producto["nombre"],
        "cantidad": cantidad,
        "importe": round(producto["precio"] * cantidad, 2),
        "fecha": fecha,
    }


def agregar_venta(ventas: Iterable[Venta], venta: Venta) -> List[Venta]:
    return [*ventas, venta]


def convertir_fecha_venta(fecha: str) -> Optional[datetime]:
    try:
        return datetime.strptime(fecha, FECHA_VENTA)
    except (TypeError, ValueError):
        return None


def convertir_fecha_iso(valor: str) -> Optional[date]:
    try:
        return datetime.strptime(valor, FECHA_ISO).date()
    except (TypeError, ValueError):
        return None


def normalizar_venta(venta: Venta, precios_por_nombre: Dict[str, float]) -> Venta:
    cantidad = int(venta.get("cantidad", 0))
    producto = venta.get("producto", "Producto no identificado")
    importe = venta.get("importe")

    if importe is None:
        importe = precios_por_nombre.get(producto, 0) * cantidad

    fecha = venta.get("fecha", "")
    fecha_convertida = convertir_fecha_venta(fecha)

    return {
        "producto_id": venta.get("producto_id"),
        "producto": producto,
        "cantidad": cantidad,
        "importe": round(float(importe), 2),
        "fecha": fecha,
        "fecha_iso": fecha_convertida.date().isoformat() if fecha_convertida else "",
    }


def preparar_ventas(ventas: Iterable[Venta], productos: Iterable[Dict[str, Any]]) -> List[Venta]:
    precios_por_nombre = {producto["nombre"]: producto["precio"] for producto in productos}
    return [normalizar_venta(venta, precios_por_nombre) for venta in ventas]


def ordenar_ventas_recientes(ventas: Iterable[Venta]) -> List[Venta]:
    return list(reversed(list(ventas)))


def ultimas_ventas(ventas: Iterable[Venta], limite: int = 5) -> List[Venta]:
    return ordenar_ventas_recientes(ventas)[:limite]


def filtrar_ventas_por_periodo(
    ventas: Iterable[Venta],
    periodo: str,
    fecha_inicio: str = "",
    fecha_fin: str = "",
    hoy: Optional[date] = None,
) -> List[Venta]:
    ventas_lista = list(ventas)
    fecha_hoy = hoy or date.today()

    if periodo == "todas":
        return ventas_lista

    if periodo == "rango":
        inicio = convertir_fecha_iso(fecha_inicio) or date.min
        fin = convertir_fecha_iso(fecha_fin) or date.max
        inicio, fin = (inicio, fin) if inicio <= fin else (fin, inicio)
        return [
            venta
            for venta in ventas_lista
            if venta.get("fecha_iso") and inicio <= convertir_fecha_iso(venta["fecha_iso"]) <= fin
        ]

    return [venta for venta in ventas_lista if venta.get("fecha_iso") == fecha_hoy.isoformat()]


def total_ingresos(ventas: Iterable[Venta]) -> float:
    return round(
        reduce(lambda total, venta: total + float(venta.get("importe", 0)), ventas, 0),
        2,
    )


def total_unidades_vendidas(ventas: Iterable[Venta]) -> int:
    return reduce(lambda total, venta: total + int(venta.get("cantidad", 0)), ventas, 0)


def resumen_ventas(ventas: Iterable[Venta]) -> Dict[str, Any]:
    ventas_lista = list(ventas)
    return {
        "operaciones": len(ventas_lista),
        "unidades": total_unidades_vendidas(ventas_lista),
        "ingresos": total_ingresos(ventas_lista),
    }
