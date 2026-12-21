import ipaddress
import socket

PRIVATE_NETWORKS=tuple(ipaddress.IPv4Network(value) for value in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'))


def private_ipv4(value):
    try:
        address=ipaddress.IPv4Address(value)
    except ipaddress.AddressValueError:
        return False
    return any(address in network for network in PRIVATE_NETWORKS)


def local_ipv4():
    candidates=[]
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as route:
            # Consultar la ruta no envía datos al destino.
            route.connect(('192.0.2.1',9))
            candidates.append(route.getsockname()[0])
    except OSError:
        pass
    try:
        candidates.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    for value in dict.fromkeys(candidates):
        if not private_ipv4(value):
            continue
        try:
            with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as probe:
                probe.bind((value,0))
            return value
        except OSError:
            continue
    raise ValueError('No se detectó una IPv4 privada activa. Conectá la PC a Wi-Fi o Ethernet, o indicá la IP manualmente.')
