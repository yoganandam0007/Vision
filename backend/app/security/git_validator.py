import ipaddress
import socket
import urllib.parse
import subprocess
from pathlib import Path
from typing import Tuple

BLOCKED_IP_NETWORKS = [
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("169.254.0.0/16"),  # Link-local / Cloud metadata
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
]

class GitValidationError(Exception):
    pass

def validate_git_url(url: str) -> None:
    """Validates a git URL to prevent SSRF and unsafe schemes."""
    if not url or not url.strip():
        raise GitValidationError("Git URL cannot be empty")
    
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme.lower() not in ("https", "http"):
        raise GitValidationError("Only HTTPS/HTTP Git repository URLs are permitted")
    
    hostname = parsed.hostname
    if not hostname:
        raise GitValidationError("Invalid Git URL: missing hostname")
    
    # Check for localhost / loopback string matches
    if hostname.lower() in ("localhost", "127.0.0.1", "0.0.0.0", "::1", "metadata.google.internal"):
        raise GitValidationError("Access to localhost or private network addresses is forbidden")
    
    # Try resolving hostname to IP to protect against SSRF DNS rebinding
    try:
        addr_info = socket.getaddrinfo(hostname, None)
        for _, _, _, _, sockaddr in addr_info:
            ip_str = sockaddr[0]
            ip_obj = ipaddress.ip_address(ip_str)
            for network in BLOCKED_IP_NETWORKS:
                if ip_obj in network:
                    raise GitValidationError(f"Target host resolves to blocked private address: {ip_str}")
    except (socket.gaierror, ValueError) as e:
        if isinstance(e, GitValidationError):
            raise
        # Allow if offline / mocked, but if resolution fails, don't crash unless invalid
        pass

def clone_git_repo(repo_url: str, destination_dir: Path, timeout_seconds: int = 40) -> Tuple[bool, str]:
    """Clones a git repository with shallow depth and a strict timeout."""
    validate_git_url(repo_url)
    destination_dir = destination_dir.resolve()
    destination_dir.mkdir(parents=True, exist_ok=True)
    
    cmd = [
        "git", "clone",
        "--depth", "1",
        "--single-branch",
        repo_url,
        str(destination_dir)
    ]
    
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False
        )
        if proc.returncode != 0:
            return False, f"Git clone failed: {proc.stderr.strip() or proc.stdout.strip()}"
        return True, "Successfully cloned repository"
    except subprocess.TimeoutExpired:
        return False, f"Git clone timed out after {timeout_seconds}s"
    except Exception as e:
        return False, f"Git clone error: {str(e)}"
