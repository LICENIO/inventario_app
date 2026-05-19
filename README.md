# Inventario Pro

Aplicacion web para administrar inventario y ventas de una tienda. El proyecto esta organizado para demostrar programacion funcional: las rutas de Flask gestionan entrada/salida, mientras que la logica central transforma datos mediante funciones puras.

## Funcionalidades

- Registro, edicion y eliminacion de productos.
- Venta de productos con validacion de stock.
- Busqueda por nombre, categoria y estado.
- Panel con metricas de stock, ventas, productos criticos y valor del inventario.
- Lista accionable de productos con bajo stock y reposicion sugerida.
- Historial de ventas filtrable por hoy, rango de fechas o todas las ventas.
- Reportes de productos mas vendidos, baja rotacion y resumen por categoria.
- Persistencia en archivos JSON.

## Enfoque funcional

La logica principal esta en `app/models/inventario.py`, `app/models/producto.py` y `app/models/venta.py`.

- Las funciones reciben datos y devuelven nuevos datos.
- No se mutan los productos originales al editar, vender o eliminar.
- Se usan transformaciones con `map`, `filter`, `reduce`, comprensiones y ordenamiento funcional.
- Los efectos externos quedan aislados en `app/app.py`: lectura de formularios, archivos JSON y renderizado.

## Ejecucion local

```bash
pip install -r requirements.txt
python app/app.py
```

Luego abre `http://127.0.0.1:5000`.

## Estructura

```text
app/
  app.py                 Rutas Flask y persistencia JSON
  data/                  Datos de productos y ventas
  models/
    producto.py          Funciones puras de producto
    inventario.py        Transformaciones y reportes de inventario
    venta.py             Funciones puras de venta y filtros por fecha
  static/css/styles.css  Estilos de interfaz
  templates/             Vistas HTML
```
