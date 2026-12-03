# -*- coding: utf-8 -*-
"""Red: conexiones TCP con mensajes JSON por líneas y descubrimiento LAN por UDP."""
import json
import socket
import time
from collections import deque
from data import PORT, DISCOVERY_PORT, VERSION


def _dumps(o):
    return (json.dumps(o, separators=(',', ':'), ensure_ascii=False) + '\n').encode('utf-8')


class Conn:
    """Conexión TCP no bloqueante."""
    MAX_OUT = 4_000_000

    def __init__(self, sock):
        self.sock = sock
        sock.setblocking(False)
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self.inbuf = bytearray()
        self.out = bytearray()
        self.alive = True

    @staticmethod
    def connect(host, port=PORT, timeout=4.0):
        s = socket.create_connection((host, port), timeout=timeout)
        return Conn(s)

    def congested(self):
        return len(self.out) > 300_000

    def send(self, obj):
        if not self.alive:
            return
        if len(self.out) > self.MAX_OUT:
            self.alive = False
            return
        self.out += _dumps(obj)
        self.flush()

    def flush(self):
        while self.out and self.alive:
            try:
                n = self.sock.send(self.out)
                if n <= 0:
                    break
                del self.out[:n]
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                self.alive = False

    def recv(self):
        msgs = []
        if not self.alive:
            return msgs
        while True:
            try:
                data = self.sock.recv(262144)
                if not data:
                    self.alive = False
                    break
                self.inbuf += data
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                self.alive = False
                break
        while True:
            i = self.inbuf.find(b'\n')
            if i < 0:
                break
            line = bytes(self.inbuf[:i])
            del self.inbuf[:i + 1]
            if line:
                try:
                    msgs.append(json.loads(line.decode('utf-8')))
                except ValueError:
                    pass
        return msgs

    def close(self):
        self.alive = False
        try:
            self.sock.close()
        except OSError:
            pass


class LocalConn:
    """Conexión en memoria (para el jugador anfitrión)."""

    def __init__(self):
        self.q = deque()
        self.peer = None
        self.alive = True
        self.out = b''

    @staticmethod
    def pair():
        a, b = LocalConn(), LocalConn()
        a.peer, b.peer = b, a
        return a, b

    def congested(self):
        return False

    def send(self, obj):
        self.peer.q.append(obj)

    def flush(self):
        pass

    def recv(self):
        out = list(self.q)
        self.q.clear()
        return out

    def close(self):
        self.alive = False


class Listener:
    def __init__(self, port=PORT):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(('', port))
        self.sock.listen(8)
        self.sock.setblocking(False)

    def accept(self):
        out = []
        while True:
            try:
                s, addr = self.sock.accept()
                out.append((Conn(s), addr))
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                break
        return out

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class Broadcaster:
    """El anfitrión anuncia su partida en la LAN."""

    def __init__(self, name):
        self.name = name
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.setblocking(False)
        self.t = 0

    def tick(self, info):
        now = time.time()
        if now - self.t < 1.0:
            return
        self.t = now
        msg = json.dumps(dict(nocturna=VERSION, name=self.name, port=PORT, **info)).encode()
        for addr in ('<broadcast>', '255.255.255.255'):
            try:
                self.sock.sendto(msg, (addr, DISCOVERY_PORT))
                break
            except OSError:
                continue

    def close(self):
        self.sock.close()


class Discovery:
    """Escucha anuncios de partidas en la LAN."""

    def __init__(self):
        self.games = {}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if hasattr(socket, 'SO_REUSEPORT'):
            try:
                self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
            except OSError:
                pass
        try:
            self.sock.bind(('', DISCOVERY_PORT))
            self.ok = True
        except OSError:
            self.ok = False
        self.sock.setblocking(False)

    def poll(self):
        while self.ok:
            try:
                data, addr = self.sock.recvfrom(4096)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                break
            try:
                d = json.loads(data.decode())
                if d.get('nocturna') == VERSION:
                    d['ip'] = addr[0]
                    d['seen'] = time.time()
                    self.games[addr[0]] = d
            except ValueError:
                pass
        now = time.time()
        for k in [k for k, v in self.games.items() if now - v['seen'] > 4]:
            del self.games[k]
        return list(self.games.values())

    def close(self):
        self.sock.close()


def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return '127.0.0.1'
