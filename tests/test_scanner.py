
import sys
import os

# Add the project root directory to Python's import path
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from app.scanner.port_scanner import scan_ports

target_ip = "127.0.0.1"

print("Starting Port Scan...")
print("Target:", target_ip)
print("------------------------")

results = scan_ports(target_ip, 1, 100)

for result in results:
    print(
        f"Port: {result['port']} "
        f"| Status: {result['status']}"
    )

print("------------------------")
print("Scan Completed!")
