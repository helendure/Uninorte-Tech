from pathlib import Path
import json
import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from dotenv import dotenv_values
from pypdf import PdfReader, PdfWriter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'entrega_final'


def main():
    reader=PdfReader(OUT/'INFORME_FINAL_UNINORTE_TECH.pdf')
    writer=PdfWriter()
    for page in reader.pages:
        if 'Ficha de conformidad' in (page.extract_text() or '').split('\n')[0]:
            writer.add_page(page)
    assert len(writer.pages)==1
    with (OUT/'FICHA_CONFORMIDAD_USUARIOS.pdf').open('wb') as file:writer.write(file)
    source_zip=OUT/'UNINORTE_TECH_CODIGO_GITHUB.zip'
    candidate=[]
    for folder in ('app','tests','scripts','entrega_final'):
        candidate.extend(p for p in (ROOT/folder).rglob('*') if p.is_file())
    candidate.extend(p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() in ('.py','.txt','.md','.bat'))
    candidate.extend([ROOT/'.gitignore',ROOT/'.env.example'])
    forbidden={'.venv','__pycache__','.git','instance','.pytest_cache','.agents','.codex'}
    candidate=sorted(set(p for p in candidate if not (set(p.relative_to(ROOT).parts)&forbidden)
        and p.suffix.lower() not in ('.zip','.db','.bak','.sqlite','.sqlite3','.pyc','.log')
        and not p.name.startswith('~$') and 'credencial' not in p.name.lower()))
    values=[]
    key=dotenv_values(ROOT/'.env').get('SECRET_KEY')
    if key:values.append(key.encode())
    private=ROOT/'instance'/'credenciales.txt'
    if private.exists():
        for line in private.read_text(encoding='utf-8').splitlines():
            if ' = ' in line:
                value=line.split(' = ',1)[1].strip()
                if len(value)>=8:values.append(value.encode())
    for path in candidate:
        data=path.read_bytes()
        if any(value in data for value in values):
            raise RuntimeError('La copia contiene un valor privado en '+str(path.relative_to(ROOT)))
    with zipfile.ZipFile(source_zip,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in candidate:archive.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(source_zip) as archive:
        assert '.env' not in archive.namelist() and '.env.example' in archive.namelist()
        assert all(not name.startswith('instance/') for name in archive.namelist())
        count=len(archive.namelist())
        with tempfile.TemporaryDirectory(prefix='uninorte-copia-') as temporary:
            target=Path(temporary)
            archive.extractall(target)
            environment=os.environ.copy()
            environment['ADMIN_PASSWORD']=secrets.token_urlsafe(24)
            for script in ('preparar.py','init_db.py'):
                run=subprocess.run([sys.executable,'-X','utf8',script],cwd=target,env=environment,capture_output=True,text=True,encoding='utf-8',timeout=60)
                if run.returncode:raise RuntimeError('Error de instalación limpia: '+run.stderr)
            with sqlite3.connect(target/'instance'/'serviciotecnico.db') as db:
                assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0]==1
                assert db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]==0
                assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
                assert len(db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())==20
            db.close()
    reader=PdfReader(OUT/'INFORME_FINAL_UNINORTE_TECH.pdf')
    writer=PdfWriter()
    for page in reader.pages:
        if 'Ficha de conformidad' in (page.extract_text() or '').split('\n')[0]:
            writer.add_page(page)
    assert len(writer.pages)==1
    with (OUT/'FICHA_CONFORMIDAD_USUARIOS.pdf').open('wb') as file:writer.write(file)
    delivery=OUT/'UNINORTE_TECH_ENTREGA_FINAL.zip'
    with zipfile.ZipFile(delivery,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(OUT.iterdir()):
            if path.is_file() and path!=delivery:archive.write(path,path.name)
    report={'archivos_codigo':count,'sin_secretos_locales':True,'instalacion_limpia':True,
            'tablas':20,'informe_paginas':len(reader.pages),
            'manual_paginas':len(PdfReader(OUT/'MANUAL_USUARIO_UNINORTE_TECH.pdf').pages),
            'presentacion_paginas':len(PdfReader(OUT/'DEFENSA_FINAL_UNINORTE_TECH.pdf').pages)}
    (ROOT/'instance'/'entrega_final'/'paquetes_revision.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
    print(delivery)


if __name__=='__main__':main()
