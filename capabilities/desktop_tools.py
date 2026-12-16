"""Native Windows read-only desktop inspection and guarded process controls."""
import csv
import ctypes
import os
import struct
import subprocess
import time
from pathlib import Path


PROTECTED_PROCESSES = {
    "system", "system idle process", "registry", "smss.exe", "csrss.exe",
    "wininit.exe", "services.exe", "lsass.exe", "svchost.exe", "winlogon.exe",
    "dwm.exe", "fontdrvhost.exe", "secure system", "memory compression",
    "explorer.exe", "taskhostw.exe", "runtimebroker.exe",
    "systemsettings.exe", "regedit.exe", "mmc.exe", "trustedinstaller.exe",
    "spoolsv.exe", "searchindexer.exe", "wmiprvse.exe", "conhost.exe",
}


def list_windows():
    if os.name != "nt":
        return {"available": False, "reason": "Native window enumeration is currently Windows-only."}
    user32 = ctypes.windll.user32
    windows = []
    callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def visit(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        title = ctypes.create_unicode_buffer(min(length + 1, 1024))
        user32.GetWindowTextW(hwnd, title, len(title))
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if title.value.strip():
            windows.append({"title": title.value[:500], "hwnd": int(hwnd), "pid": int(pid.value)})
        return len(windows) < 200

    callback = callback_type(visit)
    user32.EnumWindows(callback, 0)
    return {"available": True, "windows": windows}


def capture_screen(workspace):
    if os.name != "nt":
        return {"error": "Native screenshot capture is currently Windows-only."}
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    width, height = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    if width <= 0 or height <= 0 or width * height > 40_000_000:
        raise RuntimeError("Screen dimensions are invalid or exceed the safety limit.")
    screen_dc = user32.GetDC(0)
    memory_dc = gdi32.CreateCompatibleDC(screen_dc)
    bitmap = gdi32.CreateCompatibleBitmap(screen_dc, width, height)
    previous = gdi32.SelectObject(memory_dc, bitmap)
    try:
        if not gdi32.BitBlt(memory_dc, 0, 0, width, height, screen_dc, 0, 0, 0x00CC0020):
            raise RuntimeError("Windows BitBlt screen capture failed.")

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [
                ("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32),
                ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
                ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32),
                ("biSizeImage", ctypes.c_uint32), ("biXPelsPerMeter", ctypes.c_int32),
                ("biYPelsPerMeter", ctypes.c_int32), ("biClrUsed", ctypes.c_uint32),
                ("biClrImportant", ctypes.c_uint32),
            ]

        class BITMAPINFO(ctypes.Structure):
            _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", ctypes.c_uint32 * 3)]

        stride = ((width * 3 + 3) // 4) * 4
        image_size = stride * height
        info = BITMAPINFO()
        info.bmiHeader = BITMAPINFOHEADER(
            ctypes.sizeof(BITMAPINFOHEADER), width, height, 1, 24, 0,
            image_size, 0, 0, 0, 0
        )
        pixels = ctypes.create_string_buffer(image_size)
        rows = gdi32.GetDIBits(memory_dc, bitmap, 0, height, pixels, ctypes.byref(info), 0)
        if rows != height:
            raise RuntimeError("Windows GetDIBits returned an incomplete screenshot.")

        output_dir = Path(workspace) / "captures"
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"desktop-{time.strftime('%Y%m%d-%H%M%S')}.bmp"
        counter = 1
        while path.exists():
            path = output_dir / f"desktop-{time.strftime('%Y%m%d-%H%M%S')}-{counter}.bmp"
            counter += 1
        file_size = 14 + 40 + image_size
        file_header = b"BM" + struct.pack("<IHHI", file_size, 0, 0, 54)
        dib_header = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, image_size, 0, 0, 0, 0)
        path.write_bytes(file_header + dib_header + pixels.raw)
        return {"success": True, "path": str(path), "width": width, "height": height, "format": "BMP"}
    finally:
        gdi32.SelectObject(memory_dc, previous)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(memory_dc)
        user32.ReleaseDC(0, screen_dc)


def process_details(pid):
    pid = int(pid)
    if pid <= 4 or pid == os.getpid():
        raise PermissionError("System and PRIME's own process cannot be terminated.")
    if os.name != "nt":
        raise RuntimeError("Guarded process termination is currently Windows-only.")
    proc = subprocess.run(
        ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
        capture_output=True, text=True, timeout=10, shell=False
    )
    rows = list(csv.reader(proc.stdout.splitlines()))
    row = next((r for r in rows if len(r) >= 2 and r[1].isdigit() and int(r[1]) == pid), None)
    if not row:
        raise ProcessLookupError(f"No process found with PID {pid}.")
    name = row[0]
    if name.casefold() in PROTECTED_PROCESSES:
        raise PermissionError(f"Protected Windows process cannot be terminated: {name}")
    return {"pid": pid, "name": name, "tasklist": row}


def preview_terminate_process(pid, force=False):
    details = process_details(pid)
    details["force"] = bool(force)
    details["warning"] = "The selected process and its child processes will be terminated; unsaved work may be lost."
    return details


def terminate_process(pid, force=False):
    details = process_details(pid)
    command = ["taskkill", "/PID", str(int(pid)), "/T"]
    if force:
        command.append("/F")
    result = subprocess.run(command, capture_output=True, text=True, timeout=20, shell=False)
    return {"returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr,
            "process": details, "terminated": result.returncode == 0}
