
import socket

def scan_port(target_ip, port):
    try:
        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(1)

        result = sock.connect_ex((target_ip, port))

        sock.close()

        if result == 0:
            return "Open"
        else:
            return "Closed"

    except socket.error:
        return "Error"


def scan_ports(target_ip, start_port, end_port):
    results = []

    for port in range(start_port, end_port + 1):
        status = scan_port(target_ip, port)

        results.append({
            "port": port,
            "status": status
        })

    return results
