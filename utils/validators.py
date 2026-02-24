import re
from datetime import datetime

def validate_email(email):
    """Validar formato de email"""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validar número de teléfono"""
    if not phone:
        return True  # Opcional
    # Acepta: +34 123456789, 123-456-789, 123456789, etc.
    pattern = r'^[\d\s\+\-\(\)]{7,20}$'
    return re.match(pattern, phone) is not None

def validate_document(document):
    """Validar documento de identidad"""
    if not document:
        return False
    # Al menos 5 caracteres alfanuméricos
    pattern = r'^[A-Za-z0-9]{5,20}$'
    return re.match(pattern, document) is not None

def validate_dates(checkin, checkout):
    """Validar que las fechas sean correctas"""
    if not checkin or not checkout:
        return False
    if checkout <= checkin:
        return False
    if checkin < datetime.now().date():
        return False
    return True

def validate_price(price):
    """Validar precio"""
    try:
        price = float(price)
        return price >= 0
    except:
        return False

def validate_capacity(capacity):
    """Validar capacidad"""
    try:
        capacity = int(capacity)
        return 1 <= capacity <= 10
    except:
        return False

def validate_required_fields(data, required_fields):
    """Validar que los campos requeridos no estén vacíos"""
    missing = []
    for field in required_fields:
        if not data.get(field):
            missing.append(field)
    return missing

def validate_password_strength(password):
    """Validar fortaleza de contraseña"""
    if len(password) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres"
    
    if not re.search(r"[A-Z]", password):
        return False, "La contraseña debe tener al menos una mayúscula"
    
    if not re.search(r"[a-z]", password):
        return False, "La contraseña debe tener al menos una minúscula"
    
    if not re.search(r"\d", password):
        return False, "La contraseña debe tener al menos un número"
    
    return True, "Contraseña válida"