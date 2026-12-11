import json
import socket
from .config import HOST, PORT

def request(payload):
    data = (json.dumps(payload) + "\n").encode("utf-8")
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(data)
        chunks = []
        while True:
            part = sock.recv(65536)
            if not part:
                break
            chunks.append(part)
            if b"\n" in part:
                break
    if not chunks:
        raise ConnectionError("Backend returned no response.")
    return json.loads(b"".join(chunks).split(b"\n", 1)[0].decode("utf-8"))
