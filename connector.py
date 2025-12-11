from socket import *
import time

DISCOVERY_PORT = 50000
TCP_PORT = 65433

# --- UDP Broadcast to find the host ---
sock = socket(AF_INET, SOCK_DGRAM)
sock.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)
sock.settimeout(3)

print("Broadcasting discovery request...")
sock.sendto(b"DISCOVER", ("255.255.255.255", DISCOVERY_PORT))

try:
    data, addr = sock.recvfrom(1024)
    if data == b"HOST_HERE":
        host_ip = addr[0]
        print("Host found at:", host_ip)
except timeout:
    print("No host found.")
    exit()

# --- Connect using TCP ---
tcp = socket(AF_INET, SOCK_STREAM)
tcp.connect((host_ip, TCP_PORT))
print("Connected to host!")

tcp.sendall(b"Hello from client!")
print(tcp.recv(1024))
