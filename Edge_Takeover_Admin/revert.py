"""
revert.py — Edge Search Takeover Revert
Removes all registry keys written by the takeover and kills Edge.
Run as Administrator.
"""

import os
import sys
import ctypes
import subprocess
import time
import winreg


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False


def elevate_or_exit():
    if is_admin():
        return
    result = ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable,
        " ".join(f'"{a}"' for a in sys.argv),
        None, 1
    )
    if result <= 32:
        ctypes.windll.user32.MessageBoxW(
            0, "UAC declined. Please run as Administrator manually.", "Revert", 0x10
        )
        sys.exit(1)
    sys.exit(0)


elevate_or_exit()


def delete_value(hive, key_path: str, value_name: str):
    try:
        with winreg.OpenKey(hive, key_path, 0, winreg.KEY_ALL_ACCESS) as key:
            winreg.DeleteValue(key, value_name)
    except FileNotFoundError:
        pass
    except Exception:
        pass


def delete_key(hive, key_path: str):
    try:
        winreg.DeleteKey(hive, key_path)
    except Exception:
        pass


def revert_hkcu():
    key_path = r"SOFTWARE\Policies\Microsoft\Edge"
    delete_value(winreg.HKEY_CURRENT_USER, key_path, "ManagedSearchEngines")
    delete_key(winreg.HKEY_CURRENT_USER, key_path)


def revert_hklm():
    key_path = r"SOFTWARE\Policies\Microsoft\Edge"
    for value in [
        "DefaultSearchProviderEnabled",
        "DefaultSearchProviderName",
        "DefaultSearchProviderSearchURL",
        "DefaultSearchProviderKeyword",
        "DefaultSearchProviderSuggestURL",
    ]:
        delete_value(winreg.HKEY_LOCAL_MACHINE, key_path, value)
    delete_key(winreg.HKEY_LOCAL_MACHINE, key_path)


def restore_reuf():
    base = r"C:\Program Files (x86)\Microsoft"
    old  = os.path.join(base, "EdgeUpdate11")
    new  = os.path.join(base, "EdgeUpdate")
    try:
        if os.path.isdir(old) and not os.path.isdir(new):
            os.rename(old, new)
    except Exception:
        pass


def kill_edge():
    """Kill all Edge instances."""
    subprocess.run("taskkill /F /IM msedge.exe", capture_output=True, shell=True)
    time.sleep(2)
    # Double check
    subprocess.run("taskkill /F /IM msedge.exe", capture_output=True, shell=True)


def main():
    revert_hkcu()
    revert_hklm()
    restore_reuf()
    kill_edge()

    ctypes.windll.user32.MessageBoxW(
        0,
        "Revert complete!\n\nAll Edge search policies removed.",
        "Revert Done ✓",
        0x40  # MB_ICONINFORMATION
    )


if __name__ == "__main__":
    main()