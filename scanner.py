import socket
import threading
from datetime import datetime

target = "127.0.0.1"  # Only scan yourself for now
open_ports = []
lock = threading.Lock()

def scan_port(port):
    # YOUR TASK:
    # 1. Create a socket object (TCP, IPv4)
    # 2. Set a timeout so it doesn't wait forever
    # 3. Try to connect to (target, port)
    # 4. If connection succeeds → port is open
    #    Store it in open_ports (use the lock!)
    # 5. Close the socket
    # 6. Handle the exception when connection is refused
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)

    try:
        s.connect((target, port))
        with lock:
            open_ports.append(port)
            try:
                service = socket.getservbyport(port)
            except(OSError):
                service = 'unknown'
            print(f"Port {port} is open ({service})")
    except(ConnectionRefusedError, socket.timeout):
        pass
    finally:
        s.close()

def run_scanner(start_port, end_port):
    threads = []
    for port in range(start_port, end_port + 1):
        t = threading.Thread(target=scan_port, args=(port,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

if __name__ == "__main__":
    print(f"Scanning {target} — started at {datetime.now()}")
    run_scanner(1, 1025)
    print(f"\nOpen ports: {sorted(open_ports)}")
    print(f"Done at {datetime.now()}")