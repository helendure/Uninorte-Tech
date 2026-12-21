from pathlib import Path
import secrets
from dotenv import dotenv_values, set_key
ROOT = Path(__file__).resolve().parent

def prepare():
    target = ROOT / '.env'
    if not target.exists():
        target.write_text((ROOT / '.env.example').read_text(encoding='utf-8'), encoding='utf-8')
        set_key(str(target), 'SECRET_KEY', secrets.token_urlsafe(48))
    elif not dotenv_values(target).get('SECRET_KEY'):
        raise SystemExit('El .env existente no tiene SECRET_KEY. Configure una clave aleatoria antes de iniciar.')
    print('Configuracion disponible. SQLite: instance/serviciotecnico.db')

if __name__ == '__main__':
    prepare()
