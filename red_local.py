import argparse
import os
import socket
import urllib.request
from network_config import local_ipv4, private_ipv4


def base_url(address):
    return f'http://{address}:5000'


def already_running(address):
    try:
        with socket.create_connection((address,5000),timeout=1):
            pass
    except OSError:
        return False
    try:
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(base_url(address)+'/login',timeout=3) as response:
            if b'UNINORTE' in response.read(65536):
                return True
    except Exception:
        pass
    raise ValueError('El puerto 5000 está ocupado por otra aplicación. Cerrá esa instancia antes de iniciar.')


def main():
    parser=argparse.ArgumentParser(description='UNINORTE TECH: inicio en la red actual.')
    parser.add_argument('ip',nargs='?',help='IPv4 opcional; si se omite se detecta automáticamente.')
    parser.add_argument('--local',action='store_true',help='Usar únicamente esta computadora.')
    parser.add_argument('--direccion',action='store_true',help='Mostrar la dirección y salir.')
    args=parser.parse_args()
    if args.local and args.ip:
        parser.error('Elegí --local o una dirección IP, no ambas opciones.')
    try:
        address='127.0.0.1' if args.local else (args.ip or local_ipv4())
        if not args.local and not private_ipv4(address):
            raise ValueError('Usá una IPv4 privada de esta computadora.')
        with socket.socket() as probe:
            probe.bind((address,0))
        url=base_url(address)
        if args.direccion:
            print(url,flush=True)
            return
        if already_running(address):
            print(f'UNINORTE TECH ya está iniciado: {url}',flush=True)
            print('Abrí esa misma dirección en las computadoras y el celular.',flush=True)
            return
    except (ValueError,OSError) as error:
        raise SystemExit(str(error))
    os.environ['PUBLIC_BASE_URL']=url
    os.environ['FLASK_DEBUG']='0'
    from app import create_app
    from waitress import serve
    app=create_app()
    app.config['PUBLIC_BASE_URL']=url
    print(f'UNINORTE TECH: {url}',flush=True)
    print('Recepción, Técnico y celular deben utilizar esta dirección.',flush=True)
    print('Mantené esta consola abierta. Detener: Ctrl+C.',flush=True)
    serve(app,host=address,port=5000,threads=4)


if __name__=='__main__':
    main()
