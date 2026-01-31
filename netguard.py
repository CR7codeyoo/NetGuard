# ===== IMPORTS =====
import subprocess   # Run Windows commands
import time         # Sleep/delay
import os           # File checks
from datetime import datetime
import winsound     # Sound alerts

# ===== COLOR CODES =====
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

# ===== PASSWORD =====
PASSWORD = "admin123"  # Change this to your own secure password

# Ask user for password before anything
attempt = input(f"{YELLOW}Enter password: {RESET}")
if attempt != PASSWORD:
    print('f,{RED}'"Wrong password! Exiting...{RESET}")
    exit()

# ===== FILES =====
KNOWN_DEVICES_FILE = "known_devices.txt"
LOG_FILE = "scan_log.txt"

# ===== NETWORK SCAN FUNCTION =====
def scan_network():
    """Scan network using arp -a"""
    output = subprocess.check_output("arp -a", shell=True).decode()
    lines = output.split("\n")
    devices = []
    for line in lines:
        parts = line.split()
        if len(parts) >= 3 and parts[0][0].isdigit():
            ip = parts[0]
            mac = parts[1]
            devices.append((ip, mac))
    return devices

# ===== KNOWN DEVICES =====
def load_known_devices():
    known = set()
    if os.path.exists(KNOWN_DEVICES_FILE):
        with open(KNOWN_DEVICES_FILE, "r") as f:
            for line in f:
                known.add(line.strip())
    return known

def save_known_devices(devices):
    with open(KNOWN_DEVICES_FILE, "w") as f:
        for ip, mac in devices:
            f.write(mac + "\n")

def log_event(message):
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now()}] {message}\n")

# ===== DISPLAY =====
def show_devices(devices):
    print(f"\n{CYAN}Connected devices:{RESET}\n")
    for i, (ip, mac) in enumerate(devices, 1):
        print(f"{GREEN}{i}.{RESET} IP: {ip} | MAC: {mac}")
    print(f"\n{YELLOW}Total devices:{RESET} {len(devices)}")

# ===== NEW DEVICE DETECTION =====
def detect_new_devices(devices, known_macs):
    new_devices = []
    for ip, mac in devices:
        if mac not in known_macs:
            new_devices.append((ip, mac))
            winsound.Beep(1000, 500)  # Alert sound
    return new_devices

# ===== MENU =====
def main_menu():
    print(f"""
{CYAN}==============================
   NETWORK GUARD (CLI)
=============================={RESET}
{GREEN}1{RESET}. Scan network
{GREEN}2{RESET}. Scan & detect new devices
{GREEN}3{RESET}. Save current devices as trusted
{GREEN}4{RESET}. Continuous monitoring
{GREEN}5{RESET}. Exit
""")

# ===== MAIN LOOP =====
while True:
    main_menu()
    choice = input(f"{YELLOW}Select an option:{RESET} ")

    if choice == "1":
        devices = scan_network()
        show_devices(devices)
        log_event("Manual scan")

    elif choice == "2":
        devices = scan_network()
        known = load_known_devices()
        new_devices = detect_new_devices(devices, known)
        show_devices(devices)

        if new_devices:
            print(f"\n{RED}⚠️ NEW DEVICES DETECTED!{RESET}")
            for ip, mac in new_devices:
                print(f"{RED}NEW{RESET} -> IP: {ip} | MAC: {mac}")
                log_event(f"New device detected: {ip} {mac}")
        else:
            print(f"\n{GREEN}No new devices found.{RESET}")

    elif choice == "3":
        devices = scan_network()
        save_known_devices(devices)
        print(f"\n{GREEN}Devices saved as trusted.{RESET}")
        log_event("Trusted devices updated")

    elif choice == "4":
        print(f"\n{CYAN}Monitoring started (CTRL + C to stop)...{RESET}")
        known = load_known_devices()
        try:
            while True:
                devices = scan_network()
                new_devices = detect_new_devices(devices, known)
                if new_devices:
                    print(f"\n{RED}⚠️ ALERT: NEW DEVICE DETECTED!{RESET}")
                    for ip, mac in new_devices:
                        print(f"{RED}NEW{RESET} -> IP: {ip} | MAC: {mac}")
                        log_event(f"New device detected: {ip} {mac}")
                time.sleep(30)
        except KeyboardInterrupt:
            print(f"\n{YELLOW}Monitoring stopped.{RESET}")

    elif choice == "5":
        print(f"\n{CYAN}Exiting Network Guard. Stay safe 😎{RESET}")
        break

    else:
        print(f"{RED}Invalid option. Try again.{RESET}")
