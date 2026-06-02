# SIGECIA Inventario

Sistema Funcional de Gestion Comercial con Analisis Inteligente de Inventario y Reabastecimiento.

Aplicacion web desarrollada con Flask para administrar productos, ventas, analisis de rotacion y decisiones de reabastecimiento. El proyecto esta organizado para demostrar programacion funcional: las rutas gestionan entrada/salida, mientras que el nucleo transforma datos mediante funciones puras.

## Modulos

- Dashboard ejecutivo: metricas de inventario, ingresos, valor de stock, producto lider y decisiones prioritarias.
- Catalogo: registro, edicion, eliminacion, busqueda y filtrado de productos.
- Ventas: registro de ventas, descuento de stock e historial filtrable por periodo.
- Analisis inteligente: demanda, punto de reorden, stock objetivo, reposicion sugerida y productos de baja rotacion.

## Enfoque funcional

La logica principal esta en `app/models/producto.py`, `app/models/inventario.py` y `app/models/venta.py`.

- Las funciones reciben datos y devuelven nuevos datos.
- No se mutan los productos originales al editar, vender, eliminar o calcular reportes.
- Se usan transformaciones con `filter`, `reduce`, comprensiones, ordenamiento funcional y composicion de funciones.
- Los efectos externos quedan aislados en `app/app.py`: lectura de formularios, archivos JSON, mensajes y renderizado.
- El reabastecimiento se calcula como una transformacion pura: demanda historica -> punto de reorden -> stock objetivo -> reposicion sugerida -> prioridad.

## Ejecucion local

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app\app.py
```

Luego abre `http://127.0.0.1:5000`.

## Ejecucion con Docker

Construir la imagen:

```bash
docker build -t sigecia-inventario .
```

Ejecutar el contenedor:

```bash
docker run --rm -p 5000:5000 sigecia-inventario
```

Luego abre `http://127.0.0.1:5000`.

## Subir a GitHub

Si el repositorio local aun no tiene remoto:

```bash
git remote add origin https://github.com/TU-USUARIO/sigecia-inventario.git
```

Guardar cambios y subir:

```bash
git add .
git commit -m "Mejora sistema comercial de inventario"
git branch -M main
git push -u origin main
```

No subas la carpeta `.venv`; ya esta ignorada por `.gitignore`.

## Rutas principales

- `/dashboard`
- `/catalogo`
- `/ventas`
- `/analisis`
- `/agregar`

## Estructura

```text
app/
  app.py                 Rutas Flask y persistencia JSON
  data/                  Datos de productos y ventas
  models/
    producto.py          Funciones puras de producto, demanda y reabastecimiento
    inventario.py        Transformaciones y reportes de inventario
    venta.py             Funciones puras de venta y filtros por fecha
  static/css/styles.css  Estilos de interfaz
  templates/             Vistas HTML por modulo
```
