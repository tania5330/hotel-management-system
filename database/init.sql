-- =====================================================
-- SISTEMA DE GESTION HOTELERA - SCRIPT COMPLETO CORREGIDO
-- =====================================================

-- Eliminar tablas en orden inverso (respetando FK)
DROP TABLE IF EXISTS consumos CASCADE;
DROP TABLE IF EXISTS pagos CASCADE;
DROP TABLE IF EXISTS estancias CASCADE;
DROP TABLE IF EXISTS reservas_habitaciones CASCADE;
DROP TABLE IF EXISTS reservas CASCADE;
DROP TABLE IF EXISTS productos CASCADE;
DROP TABLE IF EXISTS habitaciones CASCADE;
DROP TABLE IF EXISTS tipos_habitacion CASCADE;
DROP TABLE IF EXISTS clientes CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- Eliminar vistas si existen
DROP VIEW IF EXISTS v_ocupacion_actual CASCADE;
DROP VIEW IF EXISTS v_ingresos_diarios CASCADE;
DROP VIEW IF EXISTS v_estadisticas_ocupacion CASCADE;

-- Eliminar funciones si existen
DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;
DROP FUNCTION IF EXISTS check_habitacion_disponible() CASCADE;
DROP FUNCTION IF EXISTS update_total_consumos() CASCADE;

-- =====================================================
-- TABLAS FUERTES (CATÁLOGOS)
-- =====================================================

-- 1. Tabla de usuarios (Personal del hotel)
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    nombre_completo VARCHAR(150) NOT NULL,
    rol VARCHAR(30) NOT NULL DEFAULT 'recepcionista',
    activo BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_rol CHECK (rol IN ('admin', 'recepcionista', 'gerente', 'mantenimiento'))
);

-- 2. Catálogo de tipos de habitación
CREATE TABLE tipos_habitacion (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT,
    precio_base DECIMAL(10, 2) NOT NULL,
    capacidad_maxima INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_precio_positivo CHECK (precio_base > 0),
    CONSTRAINT check_capacidad_positiva CHECK (capacidad_maxima > 0)
);

-- 3. Tabla de habitaciones
CREATE TABLE habitaciones (
    id SERIAL PRIMARY KEY,
    numero_habitacion VARCHAR(10) NOT NULL UNIQUE,
    tipo_id INT NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'disponible',
    piso INT,
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_habitacion_tipo FOREIGN KEY (tipo_id) 
        REFERENCES tipos_habitacion(id) ON DELETE RESTRICT,
    CONSTRAINT check_estado_habitacion CHECK (
        estado IN ('disponible', 'ocupada', 'reservada', 'mantenimiento', 'limpieza')
    )
);

-- 4. Tabla de clientes
CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    tipo_documento VARCHAR(20) NOT NULL DEFAULT 'DNI',
    numero_documento VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE,
    nacionalidad VARCHAR(50),
    direccion TEXT,
    telefono VARCHAR(20),
    email VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_tipo_documento CHECK (
        tipo_documento IN ('DNI', 'Pasaporte', 'Cedula')
    )
);

-- 5. Tabla de productos (Para consumos)
CREATE TABLE productos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    categoria VARCHAR(50) NOT NULL DEFAULT 'Restaurante',
    precio_unitario DECIMAL(10, 2) NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT check_categoria CHECK (
        categoria IN ('Restaurante', 'Bar', 'Lavanderia', 'Spa', 'Otros')
    ),
    CONSTRAINT check_precio_no_negativo CHECK (precio_unitario >= 0)
);

-- =====================================================
-- TABLAS DÉBILES (DEPENDIENTES)
-- =====================================================

-- 6. Tabla de reservas
CREATE TABLE reservas (
    id SERIAL PRIMARY KEY,
    cliente_id INT NOT NULL,
    usuario_id INT NOT NULL,
    fecha_reserva DATE NOT NULL DEFAULT CURRENT_DATE,
    fecha_entrada DATE NOT NULL,
    fecha_salida DATE NOT NULL,
    num_huespedes INT NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'confirmada',
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reserva_cliente FOREIGN KEY (cliente_id) 
        REFERENCES clientes(id) ON DELETE RESTRICT,
    CONSTRAINT fk_reserva_usuario FOREIGN KEY (usuario_id) 
        REFERENCES usuarios(id) ON DELETE RESTRICT,
    CONSTRAINT check_estado_reserva CHECK (
        estado IN ('confirmada', 'cancelada', 'completada', 'no_show')
    ),
    CONSTRAINT check_fechas CHECK (fecha_salida > fecha_entrada),
    CONSTRAINT check_huespedes_positivos CHECK (num_huespedes > 0)
);

-- 7. Tabla de relación reservas-habitaciones
CREATE TABLE reservas_habitaciones (
    reserva_id INT NOT NULL,
    habitacion_id INT NOT NULL,
    precio_aplicado DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reserva_id, habitacion_id),
    CONSTRAINT fk_reservahab_reserva FOREIGN KEY (reserva_id) 
        REFERENCES reservas(id) ON DELETE CASCADE,
    CONSTRAINT fk_reservahab_habitacion FOREIGN KEY (habitacion_id) 
        REFERENCES habitaciones(id) ON DELETE RESTRICT
);

-- 8. Tabla de estancias (Check-in/Check-out)
CREATE TABLE estancias (
    id SERIAL PRIMARY KEY,
    reserva_id INT NOT NULL,
    habitacion_id INT NOT NULL,
    usuario_checkin_id INT NOT NULL,
    usuario_checkout_id INT NULL,  -- CORREGIDO: antes era 'ususario_checkout_id'
    fecha_checkin TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_checkout TIMESTAMP NULL,
    num_huespedes INT NOT NULL,
    estado_estancia VARCHAR(20) NOT NULL DEFAULT 'activa',
    total_consumos DECIMAL(10, 2) DEFAULT 0.00,
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_estancia_reserva FOREIGN KEY (reserva_id) 
        REFERENCES reservas(id) ON DELETE CASCADE,
    CONSTRAINT fk_estancia_habitacion FOREIGN KEY (habitacion_id) 
        REFERENCES habitaciones(id) ON DELETE RESTRICT,
    CONSTRAINT fk_estancia_checkin_user FOREIGN KEY (usuario_checkin_id) 
        REFERENCES usuarios(id) ON DELETE RESTRICT,
    CONSTRAINT fk_estancia_checkout_user FOREIGN KEY (usuario_checkout_id)  -- CORREGIDO
        REFERENCES usuarios(id) ON DELETE RESTRICT,
    CONSTRAINT check_estado_estancia CHECK (
        estado_estancia IN ('activa', 'finalizada', 'cancelada')
    )
);

-- Índice para búsqueda rápida de estancias activas
CREATE INDEX idx_estancias_activas ON estancias(habitacion_id, estado_estancia) 
    WHERE estado_estancia = 'activa';

-- 9. Tabla de consumos
CREATE TABLE consumos (
    id SERIAL PRIMARY KEY,
    estancia_id INT NOT NULL,
    producto_id INT NOT NULL,
    usuario_registro_id INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10, 2) NOT NULL,
    fecha_consumo TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_consumo_estancia FOREIGN KEY (estancia_id) 
        REFERENCES estancias(id) ON DELETE CASCADE,
    CONSTRAINT fk_consumo_producto FOREIGN KEY (producto_id) 
        REFERENCES productos(id) ON DELETE RESTRICT,
    CONSTRAINT fk_consumo_usuario FOREIGN KEY (usuario_registro_id) 
        REFERENCES usuarios(id) ON DELETE RESTRICT,
    CONSTRAINT check_cantidad_positiva CHECK (cantidad > 0),
    CONSTRAINT check_precio_positivo_consumo CHECK (precio_unitario >= 0)
);

-- 10. Tabla de pagos
CREATE TABLE pagos (
    id SERIAL PRIMARY KEY,
    estancia_id INT NOT NULL,
    usuario_registro_id INT NOT NULL,
    monto DECIMAL(10, 2) NOT NULL,
    metodo_pago VARCHAR(30) NOT NULL,
    fecha_pago TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    comprobante_referencia VARCHAR(100),
    notas TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_pago_estancia FOREIGN KEY (estancia_id) 
        REFERENCES estancias(id) ON DELETE CASCADE,
    CONSTRAINT fk_pago_usuario FOREIGN KEY (usuario_registro_id) 
        REFERENCES usuarios(id) ON DELETE RESTRICT,
    CONSTRAINT check_monto_positivo CHECK (monto > 0),
    CONSTRAINT check_metodo_pago CHECK (
        metodo_pago IN ('efectivo', 'tarjeta_credito', 'tarjeta_debito', 'transferencia', 'otros')
    )
);

-- =====================================================
-- FUNCIONES Y TRIGGERS
-- =====================================================

-- Función para actualizar updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers para updated_at
CREATE TRIGGER update_usuarios_updated_at BEFORE UPDATE ON usuarios
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tipos_habitacion_updated_at BEFORE UPDATE ON tipos_habitacion
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_habitaciones_updated_at BEFORE UPDATE ON habitaciones
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clientes_updated_at BEFORE UPDATE ON clientes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_productos_updated_at BEFORE UPDATE ON productos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_reservas_updated_at BEFORE UPDATE ON reservas
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_consumos_updated_at BEFORE UPDATE ON consumos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_pagos_updated_at BEFORE UPDATE ON pagos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_estancias_updated_at BEFORE UPDATE ON estancias
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
    
-- Agregar trigger para updated_at en reservas_habitaciones
CREATE TRIGGER update_reservas_habitaciones_updated_at BEFORE UPDATE ON reservas_habitaciones
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Función para validar disponibilidad de habitación
CREATE OR REPLACE FUNCTION check_habitacion_disponible()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM estancias e
        WHERE e.habitacion_id = NEW.habitacion_id
        AND e.estado_estancia = 'activa'
        AND e.fecha_checkout IS NULL
        AND e.id != NEW.id
    ) THEN
        RAISE EXCEPTION 'La habitación % ya está ocupada', NEW.habitacion_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_check_habitacion_disponible 
    BEFORE INSERT OR UPDATE ON estancias
    FOR EACH ROW
    WHEN (NEW.estado_estancia = 'activa')
    EXECUTE FUNCTION check_habitacion_disponible();

-- Función para actualizar total_consumos en estancia
CREATE OR REPLACE FUNCTION update_total_consumos()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE estancias 
    SET total_consumos = (
        SELECT COALESCE(SUM(cantidad * precio_unitario), 0)
        FROM consumos
        WHERE estancia_id = NEW.estancia_id
    )
    WHERE id = NEW.estancia_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_total_consumos
    AFTER INSERT OR UPDATE OR DELETE ON consumos
    FOR EACH ROW
    EXECUTE FUNCTION update_total_consumos();

-- =====================================================
-- DATOS DE PRUEBA
-- =====================================================

-- 1. Insertar usuarios (contraseña: 5330 para todos)
INSERT INTO usuarios (username, password_hash, email, nombre_completo, rol) VALUES
('admin', '$2b$12$Z1VdYG1ki8FSvtMxO04K6.lcePOYy/n4QY2Rcrzto9ASg4IXPQ3hO', 'admin@hotel.com', 'Administrador Principal', 'admin'),
('maria.garcia', '$2b$12$Z1VdYG1ki8FSvtMxO04K6.lcePOYy/n4QY2Rcrzto9ASg4IXPQ3hO', 'maria.garcia@hotel.com', 'Maria Garcia Perez', 'gerente'),
('carlos.lopez', '$2b$12$Z1VdYG1ki8FSvtMxO04K6.lcePOYy/n4QY2Rcrzto9ASg4IXPQ3hO', 'carlos.lopez@hotel.com', 'Carlos Lopez Martinez', 'recepcionista');

-- 2. Insertar tipos de habitación
INSERT INTO tipos_habitacion (nombre, descripcion, precio_base, capacidad_maxima) VALUES
('Económica', 'Habitación básica con cama individual', 45.00, 1),
('Individual', 'Habitación para una persona', 65.00, 1),
('Doble', 'Habitación para dos personas', 95.00, 2),
('Suite', 'Habitación de lujo', 150.00, 2);

-- 3. Insertar habitaciones
INSERT INTO habitaciones (numero_habitacion, tipo_id, piso, estado) VALUES
('101', 1, 1, 'disponible'),
('102', 1, 1, 'disponible'),
('201', 2, 2, 'disponible'),
('202', 2, 2, 'disponible'),
('301', 3, 3, 'disponible'),
('302', 3, 3, 'ocupada'),
('401', 4, 4, 'disponible');

-- 4. Insertar clientes
INSERT INTO clientes (tipo_documento, numero_documento, nombre, apellido, email) VALUES
('DNI', '12345678A', 'Juan', 'Martinez', 'juan@email.com'),
('DNI', '87654321B', 'Maria', 'Lopez', 'maria@email.com'),
('Pasaporte', 'AB123456', 'John', 'Smith', 'john@email.com');

-- 5. Insertar productos
INSERT INTO productos (codigo, nombre, categoria, precio_unitario) VALUES
('BEB001', 'Agua mineral', 'Bar', 2.50),
('BEB002', 'Cerveza', 'Bar', 4.50),
('COM001', 'Hamburguesa', 'Restaurante', 12.00),
('LAV001', 'Lavado de camisa', 'Lavanderia', 5.00);

-- 6. Insertar reservas
INSERT INTO reservas (cliente_id, usuario_id, fecha_entrada, fecha_salida, num_huespedes) VALUES
(1, 1, '2026-02-20', '2026-02-25', 2),
(2, 2, '2026-02-21', '2026-02-24', 1);

-- 7. Insertar reservas_habitaciones
INSERT INTO reservas_habitaciones (reserva_id, habitacion_id, precio_aplicado) VALUES
(1, 5, 95.00),
(2, 3, 65.00);

-- 8. Insertar estancias
INSERT INTO estancias (reserva_id, habitacion_id, usuario_checkin_id, num_huespedes, fecha_checkin, estado_estancia) VALUES
(1, 5, 1, 2, '2026-02-20 14:00:00', 'activa');

-- 9. Insertar consumos
INSERT INTO consumos (estancia_id, producto_id, usuario_registro_id, cantidad, precio_unitario) VALUES
(1, 1, 1, 2, 2.50),
(1, 2, 1, 1, 4.50);

-- 10. Insertar pagos
INSERT INTO pagos (estancia_id, usuario_registro_id, monto, metodo_pago) VALUES
(1, 1, 150.00, 'efectivo');

-- =====================================================
-- VISTAS ÚTILES PARA REPORTES
-- =====================================================

-- Vista de ocupación actual
CREATE OR REPLACE VIEW v_ocupacion_actual AS
SELECT 
    h.numero_habitacion,
    th.nombre AS tipo_habitacion,
    h.estado,
    CASE WHEN e.id IS NOT NULL THEN 
        CONCAT(c.nombre, ' ', c.apellido) 
    ELSE NULL END AS huesped_actual,
    TO_CHAR(e.fecha_checkin, 'DD/MM/YYYY HH24:MI') AS checkin,
    e.num_huespedes
FROM habitaciones h
LEFT JOIN tipos_habitacion th ON h.tipo_id = th.id
LEFT JOIN estancias e ON h.id = e.habitacion_id AND e.estado_estancia = 'activa'
LEFT JOIN reservas r ON e.reserva_id = r.id
LEFT JOIN clientes c ON r.cliente_id = c.id
ORDER BY h.piso, h.numero_habitacion;

-- Vista de ingresos diarios
CREATE OR REPLACE VIEW v_ingresos_diarios AS
SELECT 
    DATE(p.fecha_pago) AS fecha,
    COUNT(DISTINCT p.id) AS num_pagos,
    SUM(p.monto) AS total_ingresos,
    p.metodo_pago
FROM pagos p
GROUP BY DATE(p.fecha_pago), p.metodo_pago
ORDER BY fecha DESC;

-- =====================================================
-- VERIFICACIÓN FINAL
-- =====================================================

SELECT '✅ SCRIPT COMPLETADO CORRECTAMENTE' AS mensaje;
SELECT 'USUARIOS: ' || COUNT(*) FROM usuarios;
SELECT 'CLIENTES: ' || COUNT(*) FROM clientes;
SELECT 'HABITACIONES: ' || COUNT(*) FROM habitaciones;
