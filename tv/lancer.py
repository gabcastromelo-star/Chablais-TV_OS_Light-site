"""Démarre le programme de la TV pour un visiteur. Il ne peut joindre qu'Internet : ni le réseau de la maison ou du
serveur, ni l'autre TV, quelle que soit l'adresse demandée (redirections et noms de domaine compris)."""
import ipaddress, os, runpy, socket, sys


SORTIE = os.environ.get("SORTIE", "")        # nom:port du filtre (sortie.py), seule adresse privée permise
if SORTIE:
    from aiohttp import ClientSession
    nom, port = SORTIE.split(":")
    SORTIE = (socket.gethostbyname(nom), int(port))
    os.environ["http_proxy"] = os.environ["https_proxy"] = "http://%s:%d" % SORTIE
    os.environ["no_proxy"] = "127.0.0.1,localhost"
    ClientSession.__init__.__kwdefaults__["trust_env"] = True         # le programme de la TV passe par le filtre


def garde(evenement, args):
    if evenement == "socket.connect" and args[0].family in (socket.AF_INET, socket.AF_INET6):
        if SORTIE and tuple(args[1][:2]) == SORTIE:
            return
        ip = ipaddress.ip_address(str(args[1][0]).split("%")[0])
        ip = getattr(ip, "ipv4_mapped", None) or ip
        # les serveurs DNS de Docker passent par la bibliothèque du système, pas par ici
        if not ip.is_global or ip.is_multicast:
            raise PermissionError(f"adresse privée refusée : {ip}")


sys.addaudithook(garde)
sys.path.insert(0, os.path.join(os.environ["TV"], "server"))
sys.argv = ["chablais", "--dev", "--host", "127.0.0.1", "--port", sys.argv[1]]
runpy.run_module("chablais", run_name="__main__")
