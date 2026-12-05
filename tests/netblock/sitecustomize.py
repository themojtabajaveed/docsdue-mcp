"""Loaded automatically by Python at start-up when this folder is on PYTHONPATH (tests/test_no_network.py puts it there for a server
subprocess). Socket connects, sendto, create_connection and DNS lookups raise. Pipes and local socket pairs, which the stdio transport and asyncio
use, are unaffected."""
import socket


class NetworkBlocked(OSError):
    pass


def _blocked(*_a, **_k):
    raise NetworkBlocked("network access attempted in a network-blocked server process")


for _name in ("connect", "connect_ex", "sendto"):
    setattr(socket.socket, _name, _blocked)
for _name in ("create_connection", "getaddrinfo", "gethostbyname", "gethostbyname_ex"):
    setattr(socket, _name, _blocked)
