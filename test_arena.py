"""A two-client UDP movement experiment bound only to loopback."""
import socket
import struct
import unittest

COMMAND = struct.Struct("!Ibb")
STATE = struct.Struct("!Ibbbb")

def endpoint():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    sock.settimeout(1)
    return sock

class Arena:
    def __init__(self, peers):
        self.peers = peers
        self.last = [0, 0]
        self.xy = [0, 0, 2, 0]
        self.tick = 0

    def receive(self, sock):
        data, peer = sock.recvfrom(1024)
        if peer not in self.peers or len(data) != COMMAND.size:
            return False
        seq, dx, dy = COMMAND.unpack(data)
        player = self.peers.index(peer)
        if seq <= self.last[player] or abs(dx)+abs(dy) != 1:
            return False
        self.last[player] = seq
        i = player*2
        x, y = self.xy[i]+dx, self.xy[i+1]+dy
        if not (0 <= x < 8 and 0 <= y < 8) or [x,y] == self.xy[2-i:4-i]:
            return False
        self.xy[i:i+2] = [x,y]
        self.tick += 1
        for address in self.peers:
            sock.sendto(STATE.pack(self.tick, *self.xy), address)
        return True

class Network(unittest.TestCase):
    def test_sync(self):
        with endpoint() as server, endpoint() as a, endpoint() as b:
            arena = Arena([a.getsockname(), b.getsockname()])
            def send(client, *cmd):
                client.sendto(COMMAND.pack(*cmd), server.getsockname())
                return arena.receive(server)
            self.assertTrue(send(a, 1, 1, 0))
            self.assertFalse(send(a, 1, 0, 1))
            self.assertFalse(send(b, 1, -1, 0))
            self.assertFalse(send(b, 2, 5, 0))
            self.assertTrue(send(b, 3, 0, 1))
            for client in (a,b):
                self.assertEqual(STATE.unpack(client.recv(32)), (1,1,0,2,0))
                self.assertEqual(STATE.unpack(client.recv(32)), (2,1,0,2,1))
