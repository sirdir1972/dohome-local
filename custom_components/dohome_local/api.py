"""Local UDP protocol for DoHome outlets."""

import json
import re
import socket
from threading import Lock

PORT = 6091
TIMEOUT = 1.5
_DISCOVERY_LOCK = Lock()


class DoHomeError(Exception):
    """A DoHome request failed."""


def _receive(sock):
    return dict(
        field.split("=", 1)
        for field in sock.recv(4096).decode().strip().split("&")
        if "=" in field
    )


class Outlet:
    """Control a single outlet."""

    def __init__(self, host, name, device_id):
        self.host = host
        self.name = name
        self.device_id = device_id
        self._sid = name[-4:]
        self._lock = Lock()

    @classmethod
    def discover(cls, host):
        """Identify a plug and verify that it supports status reads."""
        try:
            with _DISCOVERY_LOCK, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(TIMEOUT)
                sock.bind(("", PORT))
                sock.connect((host, PORT))
                sock.send(b"cmd=ping\r\n")
                reply = _receive(sock)
        except (OSError, ValueError) as err:
            raise DoHomeError("Keine gültige UDP-Antwort") from err

        name = reply.get("device_name", "")
        device_id = reply.get("device_id")
        if (
            reply.get("cmd") != "pong"
            or reply.get("device_type") != "_DT-PLUG"
            or not re.fullmatch(r"Plug_[0-9a-fA-F]{4}", name)
            or not device_id
        ):
            raise DoHomeError("Keine unterstützte DoHome-Steckdose erkannt")
        outlet = cls(host, name, device_id)
        outlet.read()
        return outlet

    def _send(self, sock, command, **fields):
        operation = json.dumps({"cmd": command, **fields}, separators=(",", ":"))
        sock.send(f"cmd=ctrl&devices={{[{self._sid}]}}&op={operation}".encode())

    def _read(self):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(TIMEOUT)
                sock.connect((self.host, PORT))
                self._send(sock, 25)
                reply = _receive(sock)
                state = json.loads(reply["op"])
                power_off = state["soft_poweroff"]
                if (
                    reply.get("dev", "")[8:12].lower() != self._sid.lower()
                    or state.get("cmd") != 25
                    or power_off not in (0, 1)
                ):
                    raise ValueError("Unexpected status reply")
        except (OSError, TypeError, ValueError, KeyError) as err:
            raise DoHomeError("Steckdosenstatus konnte nicht gelesen werden") from err
        return power_off == 0

    def read(self):
        """Read the relay state."""
        with self._lock:
            return self._read()

    def set_power(self, is_on):
        """Send a power command and confirm it with a status query."""
        with self._lock:
            for _ in range(2):
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                        sock.connect((self.host, PORT))
                        self._send(sock, 5, op=int(is_on))
                    if self._read() == is_on:
                        return is_on
                except (OSError, DoHomeError):
                    continue
            raise DoHomeError("Schaltzustand konnte nicht bestätigt werden")
