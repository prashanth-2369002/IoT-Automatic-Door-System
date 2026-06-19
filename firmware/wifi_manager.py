"""
WiFi connection manager for Raspberry Pi Pico W.
Handles initial connect, reconnect on drop, and exposes the WLAN object.
"""

import network
import time
from config import WIFI_SSID, WIFI_PASSWORD, WIFI_TIMEOUT


def connect(verbose: bool = True) -> network.WLAN:
    """Connect to WiFi and return the active WLAN interface."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if wlan.isconnected():
        if verbose:
            print(f"[WiFi] Already connected — IP: {wlan.ifconfig()[0]}")
        return wlan

    if verbose:
        print(f"[WiFi] Connecting to '{WIFI_SSID}' ", end="")
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    deadline = time.time() + WIFI_TIMEOUT
    while not wlan.isconnected():
        if time.time() > deadline:
            print("\n[WiFi] Timeout — could not connect")
            return wlan
        if verbose:
            print(".", end="")
        time.sleep(0.5)

    if verbose:
        ip, mask, gateway, dns = wlan.ifconfig()
        print(f"\n[WiFi] Connected — IP: {ip}  GW: {gateway}")
    return wlan


def is_connected(wlan: network.WLAN) -> bool:
    return wlan is not None and wlan.isconnected()


def ensure_connected(wlan: network.WLAN) -> network.WLAN:
    """Reconnect if the link dropped. Returns the (possibly refreshed) WLAN."""
    if not is_connected(wlan):
        print("[WiFi] Link lost — reconnecting...")
        wlan = connect()
    return wlan
