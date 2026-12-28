"""Notices when undo or redo is pressed in Rained.

Rained doesn't tell its scripts about an undo, and they can't see painted light at all. So the preview window
checks the undo and redo shortcuts itself. It looks at those keys only, and only while Rained is the window in front.
"""
import ctypes
import json
import os
from ctypes import wintypes

MODIFIERS = {"Ctrl": 0x11, "Shift": 0x10, "Alt": 0x12, "Win": 0x5B}
KEYS = {"Backspace": 0x08, "Delete": 0x2E, "Insert": 0x2D, "Tab": 0x09, "Space": 0x20, "Enter": 0x0D,
        "Home": 0x24, "End": 0x23, "PageUp": 0x21, "PageDown": 0x22,
        "LeftArrow": 0x25, "UpArrow": 0x26, "RightArrow": 0x27, "DownArrow": 0x28,
        **{f"F{n}": 0x6F + n for n in range(1, 25)}}
HELD_GAP = 0.4      # seconds between updates while the keys are held down

user32 = ctypes.WinDLL("user32")
kernel32 = ctypes.WinDLL("kernel32")
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetAsyncKeyState.restype = ctypes.c_short
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


def parse(shortcut):
    """'Ctrl+Z' -> the Windows key codes, or None if there is no such key."""
    *mods, key = shortcut.split("+")
    code = ord(key) if len(key) == 1 and key.isalnum() and key.isascii() else KEYS.get(key)
    if code is None or any(m not in MODIFIERS for m in mods):
        return None
    return [MODIFIERS[m] for m in mods] + [code]


def shortcuts(rained_dir):
    """The undo and redo keys set in Rained."""
    keys = {"undo": "Ctrl+Z", "redo": "Ctrl+Y"}
    try:
        with open(os.path.join(rained_dir, "config", "preferences.json"), encoding="utf-8") as f:
            saved = json.load(f).get("shortcuts") or {}
        keys.update({k: saved[k] for k in keys if isinstance(saved.get(k), str)})
    except (OSError, ValueError, AttributeError):
        pass
    return [codes for codes in map(parse, keys.values()) if codes]


def window_in_front():
    return user32.GetForegroundWindow()


def program_of(window):
    """File name of the program a window belongs to."""
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
    process = kernel32.OpenProcess(0x1000, False, pid.value)        # only enough access to ask for its name
    if not process:
        return ""
    try:
        size = wintypes.DWORD(1024)
        name = ctypes.create_unicode_buffer(size.value)
        ok = kernel32.QueryFullProcessImageNameW(process, 0, name, ctypes.byref(size))
        return os.path.basename(name.value).lower() if ok else ""
    finally:
        kernel32.CloseHandle(process)


def pressed(code):
    """Is the key down now, or was it tapped since the last time this asked?"""
    return bool(user32.GetAsyncKeyState(code) & 0x8001)


class UndoKeys:
    def __init__(self, rained_dir):
        self.rained_dir, self.window, self.in_rained = rained_dir, None, False
        self.keys, self.held, self.sent = [], False, 0

    def check(self, now):
        """True when the level should be fetched again: on the press, now and then while held, and on letting go."""
        window = window_in_front()
        if window != self.window:
            self.window, self.in_rained, self.held = window, program_of(window) == "rained.exe", False
            if self.in_rained:
                self.keys = shortcuts(self.rained_dir)      # they may have been changed
                for code in {c for codes in self.keys for c in codes}:
                    pressed(code)                           # forget taps from before
        if not self.in_rained:
            return False
        state = {c: pressed(c) for codes in self.keys for c in codes}
        down = any(all(state[c] for c in codes) for codes in self.keys)
        fetch = down != self.held or (down and now - self.sent > HELD_GAP)
        self.held = down
        if fetch:
            self.sent = now
        return fetch
