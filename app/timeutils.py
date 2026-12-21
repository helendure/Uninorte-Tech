from datetime import datetime, timezone
from zoneinfo import ZoneInfo

LOCAL_ZONE = ZoneInfo('America/Asuncion')

def utcnow():
    """UTC sin zona para conservar compatibilidad con las columnas DateTime existentes."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_local(value):
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(LOCAL_ZONE)


def format_local(value, pattern='%d/%m/%Y %H:%M', empty='Pendiente'):
    if value is None:
        return empty
    if isinstance(value, datetime):
        value = to_local(value)
    return value.strftime(pattern)
