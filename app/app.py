from datetime import date, datetime
import json
import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from models.inventario import (
    agregar_producto,
    buscar_producto,
    categorias_disponibles,
    editar_producto,
    eliminar_producto,
    filtrar_productos,
    normalizar_productos,
    preparar_productos,
    productos_bajo_stock,
    productos_para_promocion,
    productos_para_reabastecer,
    productos_menos_vendidos,
    registrar_venta,
    resumen_inventario,
    resumen_por_categoria,
    top_productos,
)
from models.venta import (
    agregar_venta,
    filtrar_ventas_por_periodo,
    ordenar_ventas_recientes,
    preparar_ventas,
    resumen_ventas,
    total_ingresos,
    ultimas_ventas,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PRODUCTOS_FILE = DATA_DIR / "productos.json"
VENTAS_FILE = DATA_DIR / "ventas.json"

app = Flask(__name__)
app.secret_key = "inventario-funcional-2026"


def leer_json(ruta: Path, valor_por_defecto):
    if not ruta.exists():
        return valor_por_defecto

    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return valor_por_defecto


def guardar_json(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        json.dumps(datos, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )


def cargar_productos():
    return normalizar_productos(leer_json(PRODUCTOS_FILE, []))


def cargar_ventas():
    return leer_json(VENTAS_FILE, [])


def datos_producto_desde_formulario(formulario):
    return {
        "nombre": formulario.get("nombre", "").strip(),
        "precio": float(formulario.get("precio", 0)),
        "stock": int(formulario.get("stock", 0)),
        "categoria": formulario.get("categoria", "General").strip() or "General",
    }


def validar_producto(datos):
    if not datos["nombre"]:
        return False, "El nombre del producto es obligatorio."
    if datos["precio"] <= 0:
        return False, "El precio debe ser mayor que cero."
    if datos["stock"] < 0:
        return False, "El stock no puede ser negativo."
    return True, "Datos validos."


def contexto_operativo():
    productos = cargar_productos()
    ventas = preparar_ventas(cargar_ventas(), productos)
    return productos, ventas


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    productos, ventas = contexto_operativo()
    resumen = resumen_inventario(productos)
    productos_reabastecer = preparar_productos(productos_para_reabastecer(productos))

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        resumen=resumen,
        bajo_stock=preparar_productos(productos_bajo_stock(productos)),
        reabastecimiento=productos_reabastecer[:5],
        top_productos=preparar_productos(top_productos(productos)),
        ultimas_ventas=ultimas_ventas(ventas),
        total_ingresos=total_ingresos(ventas),
        resumen_categorias=resumen_por_categoria(productos),
    )


@app.route("/catalogo")
def catalogo():
    productos, _ventas = contexto_operativo()
    busqueda = request.args.get("buscar", "")
    categoria = request.args.get("categoria", "Todas")
    estado = request.args.get("estado", "Todos")
    productos_filtrados = filtrar_productos(productos, busqueda, categoria, estado)

    return render_template(
        "catalogo.html",
        active_page="catalogo",
        productos=preparar_productos(productos_filtrados),
        resumen=resumen_inventario(productos),
        categorias=categorias_disponibles(productos),
        filtros={"buscar": busqueda, "categoria": categoria, "estado": estado},
        estados=["Todos", "Disponible", "Critico", "Agotado", "Alta demanda"],
    )


@app.route("/ventas")
def ventas():
    productos, ventas_preparadas = contexto_operativo()
    hoy = date.today()
    periodo_ventas = request.args.get("periodo_ventas", "hoy")
    fecha_inicio = request.args.get("fecha_inicio", hoy.isoformat())
    fecha_fin = request.args.get("fecha_fin", hoy.isoformat())
    ventas_filtradas = filtrar_ventas_por_periodo(
        ventas_preparadas,
        periodo_ventas,
        fecha_inicio,
        fecha_fin,
        hoy,
    )

    return render_template(
        "ventas.html",
        active_page="ventas",
        productos=preparar_productos(productos),
        ventas_filtradas=ordenar_ventas_recientes(ventas_filtradas),
        resumen_ventas_periodo=resumen_ventas(ventas_filtradas),
        filtros_ventas={
            "periodo": periodo_ventas,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "hoy": hoy.isoformat(),
        },
    )


@app.route("/analisis")
def analisis():
    productos, ventas = contexto_operativo()

    return render_template(
        "analisis.html",
        active_page="analisis",
        reabastecimiento=preparar_productos(productos_para_reabastecer(productos)),
        baja_rotacion=preparar_productos(productos_para_promocion(productos)),
        top_productos=preparar_productos(top_productos(productos)),
        menos_vendidos=preparar_productos(productos_menos_vendidos(productos)),
        resumen_categorias=resumen_por_categoria(productos),
        total_ingresos=total_ingresos(ventas),
    )


@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        try:
            datos = datos_producto_desde_formulario(request.form)
            es_valido, mensaje = validar_producto(datos)

            if not es_valido:
                flash(mensaje, "error")
                return redirect(url_for("agregar"))

            productos = agregar_producto(cargar_productos(), datos)
            guardar_json(PRODUCTOS_FILE, productos)
            flash("Producto agregado correctamente.", "success")
            return redirect(url_for("catalogo"))
        except ValueError:
            flash("Revisa el precio y el stock ingresados.", "error")
            return redirect(url_for("agregar"))

    return render_template("agregar.html", active_page="catalogo")


@app.route("/vender", methods=["POST"])
def vender():
    try:
        id_producto = int(request.form.get("id", 0))
        cantidad = int(request.form.get("cantidad", 0))
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

        productos = cargar_productos()
        ventas = cargar_ventas()
        ok, productos_actualizados, venta, mensaje = registrar_venta(
            productos,
            id_producto,
            cantidad,
            fecha,
        )

        if ok and venta is not None:
            guardar_json(PRODUCTOS_FILE, productos_actualizados)
            guardar_json(VENTAS_FILE, agregar_venta(ventas, venta))
            flash(mensaje, "success")
        else:
            flash(mensaje, "error")
    except ValueError:
        flash("Ingresa una cantidad valida.", "error")

    return redirect(url_for("ventas"))


@app.route("/editar/<int:id_producto>", methods=["GET", "POST"])
def editar(id_producto):
    productos = cargar_productos()
    producto = buscar_producto(productos, id_producto)

    if producto is None:
        flash("Producto no encontrado.", "error")
        return redirect(url_for("catalogo"))

    if request.method == "POST":
        try:
            datos = datos_producto_desde_formulario(request.form)
            es_valido, mensaje = validar_producto(datos)

            if not es_valido:
                flash(mensaje, "error")
                return redirect(url_for("editar", id_producto=id_producto))

            productos_actualizados = editar_producto(productos, id_producto, datos)
            guardar_json(PRODUCTOS_FILE, productos_actualizados)
            flash("Producto actualizado correctamente.", "success")
            return redirect(url_for("catalogo"))
        except ValueError:
            flash("Revisa el precio y el stock ingresados.", "error")
            return redirect(url_for("editar", id_producto=id_producto))

    return render_template("editar.html", producto=producto, active_page="catalogo")


@app.route("/eliminar/<int:id_producto>", methods=["POST"])
def eliminar(id_producto):
    productos = eliminar_producto(cargar_productos(), id_producto)
    guardar_json(PRODUCTOS_FILE, productos)
    flash("Producto eliminado correctamente.", "success")
    return redirect(url_for("catalogo"))


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=False, use_reloader=False)
