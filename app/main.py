from datetime import datetime

from models.inventario import agregar_producto, registrar_venta, resumen_inventario


def mostrar_resumen(titulo, productos):
    resumen = resumen_inventario(productos)
    print(f"\n{titulo}")
    print(f"Productos: {resumen['total_productos']}")
    print(f"Unidades en stock: {resumen['stock_total']}")
    print(f"Ventas registradas: {resumen['ventas_totales']}")
    print(f"Valor del inventario: S/ {resumen['valor_inventario']:.2f}")


productos = []
productos = agregar_producto(
    productos,
    {"nombre": "Arroz Costeno", "precio": 4.50, "stock": 20, "categoria": "Alimentos"},
)
productos = agregar_producto(
    productos,
    {"nombre": "Impresora HP LaserJet", "precio": 650.00, "stock": 8, "categoria": "Tecnologia"},
)

mostrar_resumen("Resumen inicial", productos)

ok, productos, venta, mensaje = registrar_venta(
    productos,
    id_producto=1,
    cantidad=5,
    fecha=datetime.now().strftime("%d/%m/%Y %H:%M"),
)

print(f"\n{mensaje}")
if ok:
    print(f"Venta: {venta['producto']} x {venta['cantidad']} = S/ {venta['importe']:.2f}")

mostrar_resumen("Resumen actualizado", productos)
