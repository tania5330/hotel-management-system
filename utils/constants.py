# Constantes del sistema

# Estados de habitación
ESTADOS_HABITACION = {
    'disponible': '🟢 Disponible',
    'ocupada': '🔴 Ocupada',
    'reservada': '🟡 Reservada',
    'mantenimiento': '⚪ Mantenimiento',
    'limpieza': '🔵 Limpieza'
}

# Estados de reserva
ESTADOS_RESERVA = {
    'confirmada': '✅ Confirmada',
    'cancelada': '❌ Cancelada',
    'completada': '✔️ Completada',
    'no_show': '⚠️ No Show'
}

# Estados de estancia
ESTADOS_ESTANCIA = {
    'activa': '🟢 Activa',
    'finalizada': '✅ Finalizada',
    'cancelada': '❌ Cancelada'
}

# Métodos de pago
METODOS_PAGO = {
    'efectivo': '💵 Efectivo',
    'tarjeta_credito': '💳 Tarjeta Crédito',
    'tarjeta_debito': '💳 Tarjeta Débito',
    'transferencia': '🏦 Transferencia',
    'otros': '🔄 Otro'
}

# Categorías de productos
CATEGORIAS_PRODUCTO = {
    'Restaurante': '🍽️ Restaurante',
    'Bar': '🍷 Bar',
    'Lavanderia': '🧺 Lavandería',
    'Spa': '💆 Spa',
    'Otros': '📦 Otros'
}

# Roles de usuario
ROLES_USUARIO = {
    'admin': '👑 Administrador',
    'gerente': '👔 Gerente',
    'recepcionista': '🖥️ Recepcionista',
    'mantenimiento': '🔧 Mantenimiento'
}

# Tipos de documento
TIPOS_DOCUMENTO = {
    'DNI': '🇪🇸 DNI',
    'Pasaporte': '🛂 Pasaporte',
    'Cedula': '🆔 Cédula'
}

# Mensajes de error comunes
ERROR_MESSAGES = {
    'required': 'Este campo es obligatorio',
    'invalid_email': 'Email inválido',
    'invalid_phone': 'Teléfono inválido',
    'invalid_document': 'Documento inválido',
    'invalid_dates': 'Fechas inválidas',
    'not_found': 'Registro no encontrado',
    'already_exists': 'Ya existe un registro con esos datos',
    'permission_denied': 'No tienes permisos para esta acción'
}

# Mensajes de éxito
SUCCESS_MESSAGES = {
    'created': 'Registro creado exitosamente',
    'updated': 'Registro actualizado exitosamente',
    'deleted': 'Registro eliminado exitosamente',
    'checkin': 'Check-in realizado exitosamente',
    'checkout': 'Check-out realizado exitosamente',
    'payment': 'Pago registrado exitosamente',
    'reservation': 'Reserva confirmada exitosamente'
}

# Configuración de PDF
PDF_CONFIG = {
    'page_size': 'A4',
    'margin': '1cm',
    'font_family': 'Helvetica',
    'font_size_normal': 10,
    'font_size_title': 16,
    'font_size_header': 12
}

# Límites del sistema
LIMITES = {
    'max_huespedes_por_habitacion': 4,
    'max_dias_reserva': 365,
    'min_dias_anticipacion': 0,
    'max_productos_por_consumo': 50
}

# Colores para UI
COLORES = {
    'primary': '#2E86AB',
    'success': '#28A745',
    'danger': '#DC3545',
    'warning': '#FFC107',
    'info': '#17A2B8',
    'light': '#F8F9FA',
    'dark': '#343A40'
}