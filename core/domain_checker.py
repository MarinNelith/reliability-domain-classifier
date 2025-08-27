import socket
import random
import time
from datetime import datetime
from config import TIMEOUT, MIN_DELAY, MAX_DELAY, ERROR_LOG
from typing import Optional


def resolve_ip(domain: str) -> Optional[str]:
    try:
        ip = socket.gethostbyname(domain)
        return ip
    except socket.gaierror as e:
        log_error(f"{domain} - DNS resolution failed: {e}")
        return None

def check_tcp_port(ip: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def check_domain_socket(domain: str) -> tuple[str, bool]:
    ip = resolve_ip(domain)
    if not ip:
        return domain, False

    http = check_tcp_port(ip, 80)
    https = check_tcp_port(ip, 443)
    time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
    return domain, http or https

def log_error(message: str):
    with open(ERROR_LOG, "a") as f:
        f.write(f"[{datetime.now()}] {message}\n")
