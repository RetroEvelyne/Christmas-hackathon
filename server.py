[ ] # set up a p2p connection

[ ] ## establish self as host
[ ] ## allow connections to self
[ ] ### store connections to self

[ ] # send file

from socket import *
import threading

DISCOVERY_PORT = 50000
TCP_PORT = 65433

# --- UDP Discovery Listener ---
def handle_discovery():
    sock = socket(AF_INET, SOCK_DGRAM)
    sock.bind(("", DISCOVERY_PORT))
    print("Discovery listener running...")

    while True:
        data, addr = sock.recvfrom(1024)
        if data == b"DISCOVER":
            print("Discovery request from:", addr)
            # Reply with host's IP
            sock.sendto(b"HOST_HERE", addr)

# --- TCP Connection Listener ---
def handle_tcp():
    s = socket(AF_INET, SOCK_STREAM)
    s.bind(("", TCP_PORT))
    s.listen(1)
    print(f"TCP server listening on port {TCP_PORT}...")
    conn, addr = s.accept()
    print("Connected by", addr)

    while True:
        data = conn.recv(1024)
        if not data:
            break
        print("Client:", data.decode())
        conn.sendall(b"Message received")

# Run both threads
threading.Thread(target=handle_discovery, daemon=True).start()
handle_tcp()
