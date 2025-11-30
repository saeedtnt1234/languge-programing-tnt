# tnt_translator.py - advanced version with TNT import system
import sys, os, shutil, pathlib, time, re, importlib.util, types

# ==========================
# TNT -> Python Translator
# ==========================
def translate_tnt_to_python(tnt_code: str) -> str:
    code = tnt_code

    # تعریف متغیر
    code = re.sub(r'\btnt\s+([A-Za-z_]\w*)\s*=\s*(.+)', r'\1 = \2\n__tnt_types["\1"] = type(\1).__name__', code)

    # چاپ
    code = re.sub(r'\btntprint\s*\(', 'print(', code)

    # حلقه‌ها و شرط‌ها
    replacements = {
        'tnt_for': 'for',
        'saeed_while': 'while',
        'tnt_if': 'if',
        'tnt_elif': 'elif',
        'tnt_else': 'else',
        'tnt_try': 'try',
        'tnt_chatch': 'except',
        'tnt_catch': 'except',
        'tntFunc': 'def',
        'saeed_class': 'class',
        'saeed_import': 'import',
        'tnt_from': 'from',
        'tnt_input': 'tnt_input'
    }
    for k, v in replacements.items():
        code = re.sub(r'\b' + k + r'\b', v, code)

    # فایل‌سیستمی‌ها
    for cmd in ['tnt_mv','tnt_cp','tnt_rm','tnt_mkdir','tnt_rmdir','tnt_touch','tnt_ls']:
        code = re.sub(r'\b'+cmd+r'\b', cmd, code)

    return code

# ==========================
# TNT Runtime Helpers
# ==========================
def tnt_mv(src, dst):
    try:
        os.replace(src, dst)
    except Exception as e:
        print("[tnt_mv error]", e)

def tnt_cp(src, dst, recursive=False):
    try:
        if os.path.isdir(src) and recursive:
            shutil.copytree(src, dst, dirs_exist_ok=True)
        elif os.path.isfile(src):
            shutil.copy2(src, dst)
    except Exception as e:
        print("[tnt_cp error]", e)

def tnt_rm(path, recursive=False):
    try:
        if os.path.isdir(path) and recursive:
            shutil.rmtree(path)
        elif os.path.isdir(path):
            os.rmdir(path)
        else:
            os.remove(path)
    except Exception as e:
        print("[tnt_rm error]", e)

def tnt_mkdir(path, parents=False):
    try:
        if parents:
            os.makedirs(path, exist_ok=True)
        else:
            os.mkdir(path)
    except Exception as e:
        print("[tnt_mkdir error]", e)

def tnt_rmdir(path, recursive=False):
    try:
        if recursive:
            shutil.rmtree(path)
        else:
            os.rmdir(path)
    except Exception as e:
        print("[tnt_rmdir error]", e)

def tnt_touch(path):
    try:
        pathlib.Path(path).touch(exist_ok=True)
    except Exception as e:
        print("[tnt_touch error]", e)

def tnt_ls(path='.'):
    try:
        for name in os.listdir(path):
            print(name)
    except Exception as e:
        print("[tnt_ls error]", e)
import tkinter as tk
from tkinter import simpledialog

def tnt_input(prompt="Enter value: "):
    """دریافت ورودی گرافیکی در محیط TNT"""
    try:
        root = tk.Tk()
        root.withdraw()  # پنجره اصلی مخفی می‌شود
        value = simpledialog.askstring("TNT Input", prompt)
        root.destroy()
        return value if value is not None else ""
    except Exception as e:
        print("[tnt_input error]", e)
        return ""


# ==========================
# TNT Import System (.tnt)
# ==========================
def load_tnt_module(name):
    """Load .tnt file as a module"""
    filename = name + ".tnt"
    if not os.path.exists(filename):
        raise ModuleNotFoundError(f"No TNT module named '{name}'")

    with open(filename, encoding="utf8") as f:
        code = f.read()

    py_code = translate_tnt_to_python(code)
    mod = types.ModuleType(name)
    mod.__tnt_types = {}

    # تعریف توابع کمکی در scope ماژول
    helpers = {k: v for k, v in globals().items() if k.startswith("tnt_")}
    mod.__dict__.update(helpers)

    exec(py_code, mod.__dict__)
    sys.modules[name] = mod
    return mod

# Monkey-patch import hooks
import builtins
_real_import = builtins.__import__

def tnt_import_hook(name, globals=None, locals=None, fromlist=(), level=0):
    try:
        return _real_import(name, globals, locals, fromlist, level)
    except ModuleNotFoundError:
        # تلاش برای لود .tnt فایل
        if os.path.exists(name + ".tnt"):
            return load_tnt_module(name)
        raise

builtins.__import__ = tnt_import_hook

# ==========================
# Main
# ==========================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tnt_translator.py file.tnt [--show]")
        sys.exit(1)

    path = sys.argv[1]
    if not os.path.exists(path):
        print("File not found:", path)
        sys.exit(1)

    with open(path, encoding="utf8") as f:
        tnt_code = f.read()

    py_code = translate_tnt_to_python(tnt_code)
    __tnt_types = {}
    exec(py_code, globals())
