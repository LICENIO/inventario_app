CREATE DATABASE IF NOT EXISTS sigecia_inventario
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE sigecia_inventario;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS productos;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    categoria VARCHAR(80) NOT NULL DEFAULT 'General',
    ventas_totales INT NOT NULL DEFAULT 0,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ventas (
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

INSERT INTO productos (id, nombre, precio, stock, categoria, ventas_totales) VALUES
(7, 'cell', 530.00, 100, 'Tecnologia', 365),
(9, 'impresora hp', 650.00, 30, 'Tecnologia', 670),
(10, 'rj45', 1.50, 500, 'Tecnologia', 1000),
(12, 'not 13', 560.00, 0, 'Tecnologia', 12),
(13, 'celw', 2133.00, 10, 'Limpieza', 212),
(16, 'telefono', 200.00, 47, 'Tecnologia', 4),
(17, 'impresora laser', 1000.00, 0, 'Tecnologia', 200),
(18, 'gaseosa', 9.00, 11, 'Bebidas', 12),
(19, 'jugo', 7.00, 44, 'Bebidas', 24),
(20, 'laptop', 3200.00, 35, 'Tecnologia', 5),
(21, 'celular note 13', 600.00, 6, 'Tecnologia', 20);

ALTER TABLE productos AUTO_INCREMENT = 22;

INSERT INTO ventas (producto_id, producto, cantidad, importe, fecha) VALUES
(7, 'cell', 50, 26500.00, '19/05/2026 03:19'),
(12, 'not 13', 1, 560.00, '19/05/2026 03:19'),
(17, 'impresora laser', 200, 200000.00, '19/05/2026 03:23'),
(13, 'celw', 200, 426600.00, '19/05/2026 03:24'),
(16, 'telefono', 4, 800.00, '19/05/2026 03:59'),
(19, 'jugo', 24, 168.00, '19/05/2026 11:51'),
(20, 'laptop', 5, 16000.00, '19/05/2026 12:16'),
(21, 'celular note 13', 20, 12000.00, '19/05/2026 12:29'),
(18, 'gaseosa', 12, 108.00, '19/05/2026 12:31');
