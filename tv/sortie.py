"""Seule sortie des TV de démonstration : laisse passer vers Internet, jamais vers le serveur, son réseau ou les autres
conteneurs. L'adresse est contrôlée après la résolution du nom, puis c'est elle qui est jointe. Rien n'est noté."""
import asyncio, ipaddress, socket
from urllib.parse import urlsplit

PORTS, ENSEMBLE = (80, 443), asyncio.Semaphore(200)


async def ouvrir(hote, port):
    if port not in PORTS:
        raise PermissionError
    infos = await asyncio.get_running_loop().getaddrinfo(hote, port, type=socket.SOCK_STREAM)
    for ip in dict.fromkeys(i[4][0] for i in infos):
        a = ipaddress.ip_address(ip.split("%")[0])
        a = getattr(a, "ipv4_mapped", None) or a
        if not a.is_global or a.is_multicast:
            raise PermissionError
    for i in infos:
        try:
            return await asyncio.wait_for(asyncio.open_connection(i[4][0], port), 8)
        except (OSError, asyncio.TimeoutError):
            continue
    raise OSError


async def copier(lire, ecrire):
    try:
        while bout := await asyncio.wait_for(lire.read(65536), 120):
            ecrire.write(bout)
            await ecrire.drain()
    except (OSError, asyncio.TimeoutError):
        pass
    finally:
        ecrire.close()


async def client(lire, ecrire):
    async with ENSEMBLE:
        try:
            tete = await asyncio.wait_for(lire.readuntil(b"\r\n\r\n"), 15)
            ligne, *entetes = tete[:-4].split(b"\r\n")
            methode, cible, _ = ligne.decode("ascii").split(" ")
            u = urlsplit("//" + cible if methode == "CONNECT" else cible)
            if not u.hostname or (methode != "CONNECT" and u.scheme != "http"):
                raise ValueError
            r, w = await ouvrir(u.hostname, u.port or (443 if methode == "CONNECT" else 80))
            if methode == "CONNECT":
                ecrire.write(b"HTTP/1.1 200 OK\r\n\r\n")
            else:
                garder = [e for e in entetes if not e.lower().startswith((b"proxy-", b"connection:"))]
                chemin = (u.path or "/") + (f"?{u.query}" if u.query else "")
                w.write(b"\r\n".join([f"{methode} {chemin} HTTP/1.1".encode(), *garder, b"Connection: close", b"", b""]))
            await asyncio.gather(copier(lire, w), copier(r, ecrire))
        except PermissionError:
            ecrire.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
        except (ValueError, OSError, asyncio.TimeoutError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
            ecrire.write(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
        finally:
            ecrire.close()


async def principal():
    async with await asyncio.start_server(client, "0.0.0.0", 3128) as s:
        await s.serve_forever()

if __name__ == "__main__":
    asyncio.run(principal())
