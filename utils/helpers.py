import re
from datetime import datetime, date
import random
import string

def format_currency(amount):
    """Formatear monto como moneda"""
    return f"${amount:,.2f}"

def format_date(date_obj, format='%d/%m/%Y'):
    """Formatear fecha"""
    if isinstance(date_obj, str):
        date_obj = datetime.strptime(date_obj, '%Y-%m-%d')
    return date_obj.strftime(format)

def validate_email(email):
    """Validar formato de email"""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validar teléfono (simple)"""
    pattern = r'^[\d\s\+\-\(\)]{7,}$'
    return re.match(pattern, phone) is not None

def generate_reference(prefix='REF', length=8):
    """Generar referencia aleatoria"""
    chars = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choices(chars, k=length))
    return f"{prefix}{suffix}"

def calculate_nights(checkin, checkout):
    """Calcular número de noches entre dos fechas"""
    if isinstance(checkin, str):
        checkin = datetime.strptime(checkin, '%Y-%m-%d')
    if isinstance(checkout, str):
        checkout = datetime.strptime(checkout, '%Y-%m-%d')
    
    delta = checkout - checkin
    return delta.days

def truncate_string(text, max_length=50):
    """Truncar texto largo"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + '...'

def get_status_color(status):
    """Obtener color para estado"""
    colors = {
        'activa': 'green',
        'finalizada': 'blue',
        'cancelada': 'red',
        'confirmada': 'green',
        'pendiente': 'orange',
        'disponible': 'green',
        'ocupada': 'red',
        'reservada': 'orange',
        'mantenimiento': 'gray'
    }
    return colors.get(status.lower(), 'gray')

def safe_divide(a, b, default=0):
    """División segura"""
    try:
        return a / b if b != 0 else default
    except:
        return default