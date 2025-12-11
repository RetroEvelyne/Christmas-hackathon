import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import os
import random
from socket import *
import struct
import time

class ImageTransferApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Transfer (Local Network)")
        self.root.geometry("400x300")

        self.create_start_frame()

    # ---------------------------------------------------------
    # Start Screen
    # ---------------------------------------------------------
    def create_start_frame(self):
        self.clear_frame()

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Label(frame, text="Choose Mode", font=("Arial", 16)).pack(pady=20)

        tk.Button(frame, text="Send Image", width=20, command=self.create_send_frame).pack(pady=10)
        tk.Button(frame, text="Receive Image", width=20, command=self.create_receive_frame).pack(pady=10)

    # ---------------------------------------------------------
    # Send Screen
    # ---------------------------------------------------------
    def create_send_frame(self):
        self.clear_frame()

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Label(frame, text="Send Image", font=("Arial", 16)).pack(pady=10)

        self.file_label = tk.Label(frame, text="No file selected")
        self.file_label.pack(pady=5)

        tk.Button(frame, text="Choose Image", command=self.choose_file).pack(pady=5)

        # Progress bar
        self.progress = ttk.Progressbar(frame, orient="horizontal", length=250, mode="determinate")
        self.progress.pack(pady=10)

        tk.Button(frame, text="Send", command=self.start_fake_progress).pack(pady=10)
        tk.Button(frame, text="Back", command=self.create_start_frame).pack(pady=10)

        self.file_path = None
        self.sending = False
        self.almost_done_pause_done = False  # Track the 95% pause

    def choose_file(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if file_path:
            self.file_path = file_path
            self.file_label.config(text=os.path.basename(file_path))

    # Start the annoying progress system
    def start_fake_progress(self):
        if not self.file_path:
            messagebox.showwarning("No File", "Please choose an image first.")
            return

        self.progress["value"] = 0
        self.sending = True
        self.almost_done_pause_done = False
        self.progress_step()
        
        

    # The evil progress bar brain
    def progress_step(self):
        if not self.sending:
            return

        current = self.progress["value"]

        # ----- Forced 95% 5-second pause -----
        if current >= 98 and not self.almost_done_pause_done:
            self.almost_done_pause_done = True
            self.root.after(5000, self.progress_step)  # 5 second pause
            return

        # ----- Random annoying freezes -----
        # 1 in 7 chance to freeze for 0.5–2 seconds
        if random.randint(1, 7) == 1:
            delay = random.randint(500, 2000)
            self.root.after(delay, self.progress_step)
            return

        # Progress normally
        if current < 100:
            self.progress["value"] = current + random.randint(1, 4)
            self.root.after(120, self.progress_step)
        else:
            self.sending = False
            self.send_image()

    def send_image(self):
        DISCOVERY_PORT = 50000
        TCP_PORT = 65433

        # --- UDP Broadcast to find the host ---
        sock = socket(AF_INET, SOCK_DGRAM)
        sock.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)
        sock.settimeout(3)

        sock.sendto(b"DISCOVER", ("192.168.138.255", DISCOVERY_PORT))

        try:
            data, addr = sock.recvfrom(1024)
            if data == b"HOST_HERE":
                host_ip = addr[0]
                sock.close()
        except timeout:
            exit()

        # --- Connect using TCP ---
        tcp = socket(AF_INET, SOCK_STREAM)
        tcp.connect((host_ip, TCP_PORT))

        file = self.file_path
        with open(file, "rb") as file:
            f = file.read()
            length = struct.pack(">I", len(f))
            tcp.sendall(length)
            tcp.sendall(f)
        messagebox.showinfo("Sent", "Image sent successfully!\n(placeholder)")

    # ---------------------------------------------------------
    # Receive Screen
    # ---------------------------------------------------------
    def create_receive_frame(self):
        self.clear_frame()

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Label(frame, text="Receive Image", font=("Arial", 16)).pack(pady=10)

        tk.Button(frame, text="Start Listening", command=self.receive_image).pack(pady=20)
        tk.Button(frame, text="Back", command=self.create_start_frame).pack(pady=10)

    def receive_image(self):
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
                    sock.close()
                    return

        def recv_exact(socke, n):
            data = b''
            while len(data) < n:
                packet = socke.recv(n - len(data))
                if not packet:
                    raise ConnectionError("Connection closed")
                data += packet
            return data

        # --- TCP Connection Listener ---
        def handle_tcp():
            s = socket(AF_INET, SOCK_STREAM)
            s.bind(("", TCP_PORT))
            s.listen(1)
            print(f"TCP server listening on port {TCP_PORT}...")
            conn, addr = s.accept()
            print("Connected by", addr)

            length_bytes = recv_exact(conn, 4)
            length = struct.unpack(">I", length_bytes)[0]

            data = recv_exact(conn, length)

            with open('image','wb') as f:
                f.write(data)
            s.close()


        handle_discovery()
        handle_tcp()
        messagebox.showinfo("Received", "Image received!\n(placeholder)")

    # ---------------------------------------------------------
    # Helper
    # ---------------------------------------------------------
    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# ---------------------------------------------------------
# Run App
# ---------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ImageTransferApp(root)
    root.mainloop()
