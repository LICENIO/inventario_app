"""Persistencia SQL para MySQL/MariaDB.

La aplicacion usa esta capa para aislar los efectos externos de base de datos.
El analisis del inventario sigue viviendo en funciones puras dentro de models/.
"""

import os
from contextlib import contextmanager
from typing import Any, Dict, Iterable, List

import pymysql
from pymysql.cursors import DictCursor

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "sigecia_inventario"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
}


def conectar(con_base: bool = True):
    config = {**DB_CONFIG}
    if not con_base:
        config.pop("database", None)
    return pymysql.connect(**config)


@contextmanager
def cursor_sql(commit: bool = False):
    asegurar_base_datos()
    conexion = conectar()
    try:
        with conexion.cursor() as cursor:
            yield cursor
        if commit:
            conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()


def asegurar_base_datos() -> None:
    nombre_bd = DB_CONFIG["database"]
    with conectar(con_base=False) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{nombre_bd}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conexion.commit()

    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS productos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(120) NOT NULL,
                    precio DECIMAL(10, 2) NOT NULL,
                    stock INT NOT NULL DEFAULT 0,
                    categoria VARCHAR(80) NOT NULL DEFAULT 'General',
                    ventas_totales INT NOT NULL DEFAULT 0,
                    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    producto_id INT NULL,
                    producto VARCHAR(120) NOT NULL,
                    cantidad INT NOT NULL,
                    importe DECIMAL(10, 2) NOT NULL DEFAULT 0,
                    fecha VARCHAR(20) NOT NULL,
                    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_ventas_producto_id (producto_id),
                    CONSTRAINT fk_ventas_producto
                        FOREIGN KEY (producto_id)
                        REFERENCES productos(id)
                        ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )
        conexion.commit()


def normalizar_producto_sql(producto: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": int(producto["id"]),
        "nombre": producto["nombre"],
        "precio": float(producto["precio"]),
        "stock": int(producto["stock"]),
        "categoria": producto["categoria"],
        "ventas_totales": int(producto["ventas_totales"]),
    }


def normalizar_venta_sql(venta: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "producto_id": venta.get("producto_id"),
        "producto": venta["producto"],
        "cantidad": int(venta["cantidad"]),
        "importe": float(venta["importe"]),
        "fecha": venta["fecha"],
    }


def listar_productos() -> List[Dict[str, Any]]:
    with cursor_sql() as cursor:
        cursor.execute(
            """
            SELECT id, nombre, precio, stock, categoria, ventas_totales
            FROM productos
            ORDER BY id
            """
        )
        return [normalizar_producto_sql(producto) for producto in cursor.fetchall()]


def listar_ventas() -> List[Dict[str, Any]]:
    with cursor_sql() as cursor:
        cursor.execute(
            """
            SELECT producto_id, producto, cantidad, importe, fecha
            FROM ventas
            ORDER BY id
            """
        )
        return [normalizar_venta_sql(venta) for venta in cursor.fetchall()]


def insertar_producto(datos: Dict[str, Any]) -> None:
    with cursor_sql(commit=True) as cursor:
        cursor.execute(
            """
            INSERT INTO productos (nombre, precio, stock, categoria, ventas_totales)
            VALUES (%s, %s, %s, %s, 0)
            """,
            (datos["nombre"], datos["precio"], datos["stock"], datos["categoria"]),
        )


def actualizar_producto(id_producto: int, datos: Dict[str, Any]) -> None:
    with cursor_sql(commit=True) as cursor:
        cursor.execute(
            """
            UPDATE productos
            SET nombre = %s, precio = %s, stock = %s, categoria = %s
            WHERE id = %s
            """,
            (
                datos["nombre"],
                datos["precio"],
                datos["stock"],
                datos["categoria"],
                int(id_producto),
            ),
        )


def eliminar_producto(id_producto: int) -> None:
    with cursor_sql(commit=True) as cursor:
        cursor.execute("DELETE FROM productos WHERE id = %s", (int(id_producto),))


def guardar_venta(venta: Dict[str, Any], productos_actualizados: Iterable[Dict[str, Any]]) -> None:
    producto_actualizado = next(
        producto
        for producto in productos_actualizados
        if producto["id"] == int(venta["producto_id"])
    )
    with cursor_sql(commit=True) as cursor:
        cursor.execute(
            """
            UPDATE productos
            SET stock = %s, ventas_totales = %s
            WHERE id = %s
            """,
            (
                producto_actualizado["stock"],
                producto_actualizado["ventas_totales"],
                producto_actualizado["id"],
            ),
        )
        cursor.execute(
            """
            INSERT INTO ventas (producto_id, producto, cantidad, importe, fecha)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                venta["producto_id"],
                venta["producto"],
                venta["cantidad"],
                venta["importe"],
                venta["fecha"],
            ),
        )
