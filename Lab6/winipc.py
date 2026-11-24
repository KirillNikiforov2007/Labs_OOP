import ctypes
import sys
import time
import traceback
from ctypes import wintypes as wt

if sys.platform != "win32":
    raise RuntimeError("Lab6 працює лише під Windows (WinAPI: повідомлення та Clipboard).")

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

LRESULT = wt.LPARAM
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [("style", wt.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HINSTANCE), ("hIcon", wt.HANDLE),
                ("hCursor", wt.HANDLE), ("hbrBackground", wt.HANDLE), ("lpszMenuName", wt.LPCWSTR),
                ("lpszClassName", wt.LPCWSTR)]


class COPYDATASTRUCT(ctypes.Structure):
    _fields_ = [("dwData", ctypes.c_size_t), ("cbData", wt.DWORD), ("lpData", ctypes.c_void_p)]


user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
user32.RegisterClassW.restype = wt.ATOM
user32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID]
user32.CreateWindowExW.restype = wt.HWND
user32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.DefWindowProcW.restype = LRESULT
user32.DestroyWindow.argtypes = [wt.HWND]
user32.DestroyWindow.restype = wt.BOOL
user32.RegisterWindowMessageW.argtypes = [wt.LPCWSTR]
user32.RegisterWindowMessageW.restype = wt.UINT
user32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
user32.FindWindowW.restype = wt.HWND
user32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.SendMessageW.restype = LRESULT
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
user32.PostMessageW.restype = wt.BOOL
user32.SystemParametersInfoW.argtypes = [wt.UINT, wt.UINT, wt.LPVOID, wt.UINT]
user32.SystemParametersInfoW.restype = wt.BOOL
user32.OpenClipboard.argtypes = [wt.HWND]
user32.OpenClipboard.restype = wt.BOOL
user32.EmptyClipboard.restype = wt.BOOL
user32.CloseClipboard.restype = wt.BOOL
user32.SetClipboardData.argtypes = [wt.UINT, ctypes.c_void_p]
user32.SetClipboardData.restype = ctypes.c_void_p
user32.GetClipboardData.argtypes = [wt.UINT]
user32.GetClipboardData.restype = ctypes.c_void_p
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
kernel32.GetModuleHandleW.restype = wt.HMODULE
kernel32.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = ctypes.c_void_p
kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
kernel32.GlobalUnlock.restype = wt.BOOL

WM_COPYDATA = 0x004A
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
SPI_GETWORKAREA = 48

LAB6_CLASS = "OOP_Lab6_Manager"
OBJ2_CLASS = "OOP_Lab6_Object2"
OBJ3_CLASS = "OOP_Lab6_Object3"

MSG_DATA_READY = user32.RegisterWindowMessageW("OOP_Lab6_DATA_READY")
MSG_QUIT = user32.RegisterWindowMessageW("OOP_Lab6_QUIT")

CMD_GENERATE = 1
CMD_PLOT = 2


class MessageWindow:
    def __init__(self, class_name, handler):
        self.handler = handler
        self._proc = WNDPROC(self._wndproc)
        hinst = kernel32.GetModuleHandleW(None)
        wc = WNDCLASSW()
        wc.lpfnWndProc = self._proc
        wc.hInstance = hinst
        wc.lpszClassName = class_name
        user32.RegisterClassW(ctypes.byref(wc))
        self.hwnd = user32.CreateWindowExW(0, class_name, class_name, 0, 0, 0, 0, 0, None, None, hinst, None)

    def _wndproc(self, hwnd, msg, wparam, lparam):
        result = None
        try:
            result = self.handler(msg, wparam, lparam)
        except Exception:
            traceback.print_exc()
        if result is None:
            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)
        return result

    def destroy(self):
        if self.hwnd:
            user32.DestroyWindow(self.hwnd)
            self.hwnd = None


def find_window(class_name):
    return user32.FindWindowW(class_name, None)


def post_message(hwnd, msg, wparam=0, lparam=0):
    return user32.PostMessageW(hwnd, msg, wparam, lparam)


def send_copydata(hwnd, cmd, payload, sender=0):
    buf = ctypes.create_string_buffer(payload, len(payload))
    cds = COPYDATASTRUCT(cmd, len(payload), ctypes.cast(buf, ctypes.c_void_p))
    return user32.SendMessageW(hwnd, WM_COPYDATA, sender or 0, ctypes.addressof(cds))


def read_copydata(lparam):
    cds = ctypes.cast(lparam, ctypes.POINTER(COPYDATASTRUCT)).contents
    data = ctypes.string_at(cds.lpData, cds.cbData) if cds.cbData and cds.lpData else b""
    return cds.dwData, data


def work_area():
    r = wt.RECT()
    user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(r), 0)
    return r.left, r.top, r.right - r.left, r.bottom - r.top


def _open_clipboard(hwnd):
    for _ in range(20):
        if user32.OpenClipboard(hwnd):
            return
        time.sleep(0.05)
    raise OSError("Не вдалося відкрити Clipboard")


def clipboard_set_text(hwnd, text):
    data = (text + "\0").encode("utf-16-le")
    h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    p = kernel32.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    kernel32.GlobalUnlock(h)
    _open_clipboard(hwnd)
    try:
        user32.EmptyClipboard()
        if not user32.SetClipboardData(CF_UNICODETEXT, h):
            kernel32.GlobalFree(h)
            raise OSError("SetClipboardData не вдалося")
    finally:
        user32.CloseClipboard()


def clipboard_get_text(hwnd):
    _open_clipboard(hwnd)
    try:
        h = user32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ""
        p = kernel32.GlobalLock(h)
        try:
            return ctypes.wstring_at(p)
        finally:
            kernel32.GlobalUnlock(h)
    finally:
        user32.CloseClipboard()