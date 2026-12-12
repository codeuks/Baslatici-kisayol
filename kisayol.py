import os
import queue
import shutil
import string
import subprocess
import tempfile
import threading
import time
import tkinter as tk
import webbrowser
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

try:
    import winreg
except ImportError:  # Windows dışı
    winreg = None

HOME = os.path.expanduser("~")
BUILD_DIR = os.path.join(tempfile.gettempdir(), "kisayol_build")
os.makedirs(BUILD_DIR, exist_ok=True)
CREATE_NEW_CONSOLE = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
APPS = "::UYGULAMALAR::"  # Başlat Menüsü sanal konumu

# Kod dosyaları: cmd penceresinde çalıştırılır
LANGS = {
    ".py": "Python", ".js": "JavaScript", ".rb": "Ruby",
    ".c": "C", ".cpp": "C++", ".cc": "C++", ".cs": "C#", ".rs": "Rust",
}

ICONS = {
    ".py": "🐍", ".js": "🟨", ".rb": "💎", ".c": "🔧", ".cpp": "🔧", ".cc": "🔧",
    ".cs": "🔷", ".rs": "🦀",
    ".xlsx": "📊", ".xls": "📊", ".xlsm": "📊", ".csv": "📊",
    ".docx": "📝", ".doc": "📝", ".txt": "🗒️", ".md": "🗒️", ".rtf": "📝",
    ".pdf": "📕", ".pptx": "📙", ".ppt": "📙",
    ".exe": "⚙️", ".bat": "⚙️", ".cmd": "⚙️", ".msi": "⚙️",
    ".lnk": "🔗", ".url": "🔗",
    ".png": "🖼️", ".jpg": "🖼️", ".jpeg": "🖼️", ".gif": "🖼️", ".bmp": "🖼️", ".webp": "🖼️",
    ".zip": "🗜️", ".rar": "🗜️", ".7z": "🗜️",
    ".mp3": "🎵", ".wav": "🎵", ".mp4": "🎬", ".mkv": "🎬", ".avi": "🎬",
    ".html": "🌐", ".htm": "🌐", ".json": "🧾", ".xml": "🧾",
}

TYPE_NAMES = {
    ".xlsx": "Excel çalışma kitabı", ".xls": "Excel çalışma kitabı", ".xlsm": "Excel çalışma kitabı",
    ".csv": "CSV dosyası", ".docx": "Word belgesi", ".doc": "Word belgesi",
    ".txt": "Metin belgesi", ".md": "Markdown", ".pdf": "PDF belgesi",
    ".pptx": "PowerPoint sunumu", ".ppt": "PowerPoint sunumu",
    ".exe": "Uygulama", ".bat": "Toplu iş dosyası", ".cmd": "Toplu iş dosyası",
    ".lnk": "Kısayol", ".url": "İnternet kısayolu",
}

SKIP_DIRS = {
    "windows", "program files", "program files (x86)", "programdata",
    "$recycle.bin", "system volume information", "appdata",
    "node_modules", "__pycache__", "site-packages", "venv", "env",
    "target", "bin", "obj", "dist", "build", "packages",
}

QUICK_APPS = [
    ("🌐 Chrome", "chrome.exe"),
    ("🔷 Edge", "msedge.exe"),
    ("📊 Excel", "excel.exe"),
    ("📝 Word", "winword.exe"),
    ("📙 PowerPoint", "powerpnt.exe"),
    ("🗒️ Not Defteri", "notepad.exe"),
    ("🧮 Hesap Mak.", "calc.exe"),
    ("🎨 Paint", "mspaint.exe"),
    ("⌨ CMD", "cmd"),
]


# ---------------------------------------------------------------- yardımcılar
def desktop_path():
    for p in (
        os.path.join(HOME, "Desktop"),
        os.path.join(HOME, "OneDrive", "Desktop"),
        os.path.join(HOME, "OneDrive", "Masaüstü"),
    ):
        if os.path.isdir(p):
            return p
    return os.path.join(HOME, "Desktop")


def build_locations():
    locs = {
        "🖥️ Masaüstü": desktop_path(),
        "📄 Belgeler": os.path.join(HOME, "Documents"),
        "⬇️ İndirilenler": os.path.join(HOME, "Downloads"),
        "🖼️ Resimler": os.path.join(HOME, "Pictures"),
        "👤 Kullanıcı klasörü": HOME,
    }
    for letter in string.ascii_uppercase:
        drive = f"{letter}:\\"
        if os.path.exists(drive):
            locs[f"💽 {letter}: Sürücüsü"] = drive
    return {k: v for k, v in locs.items() if os.path.isdir(v)}


LOCATIONS = build_locations()
APPS_LABEL = "🧩 Uygulamalar (Başlat Menüsü)"


def fmt_size(n):
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def make_entry(name, path, is_dir, mtime, size, hidden, kind=None, ext=None):
    if ext is None:
        ext = "" if is_dir else os.path.splitext(path)[1].lower()
    if kind is None:
        if is_dir:
            kind = "Klasör"
        elif ext in LANGS:
            kind = f"{LANGS[ext]} betiği"
        elif ext in TYPE_NAMES:
            kind = TYPE_NAMES[ext]
        else:
            kind = f"{ext[1:].upper()} dosyası" if ext else "Dosya"
    return {
        "name": name, "path": path, "is_dir": is_dir, "ext": ext,
        "icon": "📁" if is_dir else ICONS.get(ext, "📄"),
        "kind": kind, "mtime": mtime, "size": size, "hidden": hidden,
    }


def list_dir(path):
    out = []
    with os.scandir(path) as it:
        for e in it:
            try:
                is_dir = e.is_dir()
                st = e.stat()
                hidden = e.name.startswith((".", "$")) or bool(
                    getattr(st, "st_file_attributes", 0) & 0x6
                )
            except OSError:
                continue
            out.append(make_entry(e.name, e.path, is_dir, st.st_mtime,
                                  0 if is_dir else st.st_size, hidden))
    return out


def list_apps():
    dirs = [
        os.path.join(os.environ.get(v, ""), r"Microsoft\Windows\Start Menu\Programs")
        for v in ("ProgramData", "APPDATA")
    ]
    seen, out = set(), []
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for cur, _subdirs, files in os.walk(d):
            for f in files:
                if not f.lower().endswith((".lnk", ".url")):
                    continue
                name = os.path.splitext(f)[0]
                low = name.lower()
                if low in seen or "uninstall" in low or "kaldır" in low:
                    continue
                seen.add(low)
                full = os.path.join(cur, f)
                try:
                    st = os.stat(full)
                    mt, sz = st.st_mtime, st.st_size
                except OSError:
                    mt, sz = 0, 0
                out.append(make_entry(name, full, False, mt, sz, False,
                                      kind="Uygulama", ext=".lnk"))
    return out


def find_app_path(exe_name):
    if winreg:
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                key_path = rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}"
                with winreg.OpenKey(hive, key_path) as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    val = (val or "").strip('"')
                    if val and os.path.exists(val):
                        return val
            except OSError:
                pass
    return shutil.which(exe_name)


# ---------------------------------------------------------------- script çalıştırma
def q(text):
    return f'"{text}"'


def find_cargo_root(start_dir):
    cur = start_dir
    for _ in range(5):
        if os.path.exists(os.path.join(cur, "Cargo.toml")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


def build_command(full_path):
    """(cwd, komut) döndürür; araç eksikse (None, hata_mesajı)."""
    file_dir = os.path.dirname(full_path)
    name = os.path.basename(full_path)
    stem, ext = os.path.splitext(name)
    ext = ext.lower()
    out_exe = os.path.join(BUILD_DIR, f"{stem}.exe")

    if ext == ".py":
        exe = shutil.which("py") or shutil.which("python")
        if not exe:
            return None, "Python (py / python) bulunamadı."
        return file_dir, f"{os.path.basename(exe)} {q(name)}"
    if ext == ".js":
        if not shutil.which("node"):
            return None, "Node.js (node) bulunamadı."
        return file_dir, f"node {q(name)}"
    if ext == ".rb":
        if not shutil.which("ruby"):
            return None, "Ruby (ruby) bulunamadı."
        return file_dir, f"ruby {q(name)}"
    if ext == ".c":
        cc = shutil.which("gcc") or shutil.which("clang")
        if not cc:
            return None, "C derleyicisi (gcc veya clang) bulunamadı."
        return file_dir, f"{os.path.basename(cc)} {q(name)} -o {q(out_exe)} && {q(out_exe)}"
    if ext in (".cpp", ".cc"):
        cxx = shutil.which("g++") or shutil.which("clang++")
        if not cxx:
            return None, "C++ derleyicisi (g++ veya clang++) bulunamadı."
        return file_dir, f"{os.path.basename(cxx)} {q(name)} -o {q(out_exe)} && {q(out_exe)}"
    if ext == ".cs":
        has_proj = any(f.endswith(".csproj") for f in os.listdir(file_dir))
        if has_proj and shutil.which("dotnet"):
            return file_dir, "dotnet run"
        if shutil.which("csc"):
            return file_dir, f"csc /nologo /out:{q(out_exe)} {q(name)} && {q(out_exe)}"
        if shutil.which("dotnet"):
            return file_dir, f"dotnet run {q(name)}"  # .NET 10+
        return None, "C# için dotnet veya csc bulunamadı."
    if ext == ".rs":
        cargo_root = find_cargo_root(file_dir)
        if cargo_root and shutil.which("cargo"):
            return cargo_root, "cargo run"
        if shutil.which("rustc"):
            return file_dir, f"rustc {q(name)} -o {q(out_exe)} && {q(out_exe)}"
        return None, "Rust için cargo / rustc bulunamadı."
    return None, "Desteklenmeyen dosya türü."


def run_script(full_path):
    if not os.path.exists(full_path):
        messagebox.showerror("Dosya Bulunamadı", f"Dosya mevcut değil:\n{full_path}")
        return
    cwd, command = build_command(full_path)
    if cwd is None:
        messagebox.showerror("Çalıştırılamadı", command)
        return
    try:
        subprocess.Popen(
            f'cmd.exe /s /k "chcp 65001>nul && {command}"',
            cwd=cwd, creationflags=CREATE_NEW_CONSOLE,
        )
    except Exception as exc:
        messagebox.showerror("Çalıştırma Hatası", f"Komut başlatılamadı:\n{exc}")


# ---------------------------------------------------------------- uygulama başlatma
def launch_app(exe_name):
    if exe_name == "cmd":
        open_cmd_here()
        return
    path = find_app_path(exe_name)
    try:
        if path:
            subprocess.Popen([path])
        else:
            os.startfile(os.path.splitext(exe_name)[0])
    except OSError:
        messagebox.showerror("Açılamadı", f"{exe_name} bulunamadı veya başlatılamadı.")


def open_in_chrome(*_):
    url = url_var.get().strip()
    chrome = find_app_path("chrome.exe")
    if not url:
        launch_app("chrome.exe")
        return
    if "://" not in url:
        url = "https://" + url
    try:
        if chrome:
            subprocess.Popen([chrome, url])
        else:
            webbrowser.open(url)
    except OSError as exc:
        messagebox.showerror("Açılamadı", str(exc))


# ---------------------------------------------------------------- durum
current = None
back_stack = []
current_entries = []
view = []
deep_mode = False
search_gen = 0
last_open = 0.0
result_queue = queue.Queue()
sort_state = {"col": "name", "rev": False}


def apply_view(*_):
    global view
    if deep_mode and not search_var.get().strip():
        load(current, record=False)
        return

    text = search_var.get().strip().lower()
    show_hidden = hidden_var.get()
    items = [
        e for e in current_entries
        if (show_hidden or not e["hidden"])
        and (not text or text in e["name"].lower() or text in e["kind"].lower())
    ]
    keyf = {
        "name": lambda e: e["name"].lower(),
        "kind": lambda e: e["kind"].lower(),
        "mtime": lambda e: e["mtime"],
        "size": lambda e: e["size"],
    }[sort_state["col"]]
    items.sort(key=keyf, reverse=sort_state["rev"])
    view = [e for e in items if e["is_dir"]] + [e for e in items if not e["is_dir"]]

    tree.delete(*tree.get_children())
    for i, e in enumerate(view):
        mtime = datetime.fromtimestamp(e["mtime"]).strftime("%d.%m.%Y %H:%M") if e["mtime"] else ""
        size = "" if e["is_dir"] or not e["size"] else fmt_size(e["size"])
        tree.insert("", "end", iid=str(i), text=f"{e['icon']}  {e['name']}",
                    values=(e["kind"], mtime, size))

    where = "Uygulamalar" if current == APPS else current
    extra = "  |  Arama sonuçları" if deep_mode else ""
    status_var.set(f"{len(view)} öğe{extra}  |  {where}")


def load(path, record=True):
    global current, current_entries, deep_mode, search_gen
    if path != APPS:
        path = os.path.normpath(path)
        if len(path) == 2 and path[1] == ":":
            path += "\\"
        if not os.path.isdir(path):
            messagebox.showerror("Hata", f"Klasör bulunamadı:\n{path}")
            return
        try:
            entries = list_dir(path)
        except PermissionError:
            messagebox.showwarning("Erişim Yok", f"Bu klasöre erişim izni yok:\n{path}")
            return
        except OSError as exc:
            messagebox.showerror("Hata", f"Klasör açılamadı:\n{exc}")
            return
    else:
        entries = list_apps()

    if record and current is not None and current != path:
        back_stack.append(current)
    search_gen += 1
    deep_mode = False
    current = path
    current_entries = entries
    path_var.set(APPS_LABEL if path == APPS else path)
    apply_view()


def navigate(path):
    load(path, record=True)


def go_back(*_):
    if back_stack:
        load(back_stack.pop(), record=False)


def go_up(*_):
    if current in (None, APPS):
        return
    parent = os.path.dirname(current)
    if parent and parent != current:
        navigate(parent)


def go_path(_event=None):
    p = path_var.get().strip().strip('"')
    if p == APPS_LABEL:
        navigate(APPS)
    elif os.path.isdir(p):
        navigate(p)
    elif os.path.isfile(p):
        open_path(p)
    else:
        messagebox.showerror("Hata", f"Yol bulunamadı:\n{p}")


def sort_by(col):
    if sort_state["col"] == col:
        sort_state["rev"] = not sort_state["rev"]
    else:
        sort_state["col"], sort_state["rev"] = col, False
    apply_view()


# ---------------------------------------------------------------- açma
def open_path(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in LANGS:
        run_script(path)
        return
    try:
        os.startfile(path)
    except OSError as exc:
        messagebox.showerror("Açılamadı", f"{path}\n\n{exc}")


def open_entry(e):
    global last_open
    now = time.time()
    if now - last_open < 0.45:  # çift tıklamada iki kez tetiklenmesin
        return
    last_open = now
    if e["is_dir"]:
        navigate(e["path"])
    else:
        open_path(e["path"])


def selected_entry():
    sel = tree.selection()
    return view[int(sel[0])] if sel else None


def open_selected(_event=None):
    e = selected_entry()
    if e is None:
        messagebox.showinfo("Seçim Yok", "Lütfen listeden bir öğe seç.")
        return
    open_entry(e)


def on_click(event):
    if tree.identify_region(event.x, event.y) not in ("tree", "cell"):
        return
    iid = tree.identify_row(event.y)
    if not iid:
        return
    tree.selection_set(iid)
    if one_click_var.get():
        open_entry(view[int(iid)])


def on_double(event):
    if one_click_var.get():
        return
    if tree.identify_row(event.y):
        open_selected()


def on_right_click(event):
    iid = tree.identify_row(event.y)
    if iid:
        tree.selection_set(iid)
        menu.tk_popup(event.x_root, event.y_root)


def open_cmd_here():
    folder = current if current and current != APPS and os.path.isdir(current) else HOME
    subprocess.Popen("cmd.exe /k", cwd=folder, creationflags=CREATE_NEW_CONSOLE)


def open_folder_explorer():
    folder = current if current and current != APPS and os.path.isdir(current) else HOME
    os.startfile(folder)


def show_in_explorer():
    e = selected_entry()
    if e is None:
        messagebox.showinfo("Seçim Yok", "Lütfen listeden bir öğe seç.")
        return
    if e["is_dir"]:
        os.startfile(e["path"])
    else:
        subprocess.Popen(["explorer", "/select,", os.path.normpath(e["path"])])


def copy_path():
    e = selected_entry()
    if e:
        root.clipboard_clear()
        root.clipboard_append(e["path"])


# ---------------------------------------------------------------- alt klasörlerde arama
def start_deep_search(_event=None):
    global search_gen
    text = search_var.get().strip()
    if not text or current in (None, APPS):
        return
    try:
        depth = max(1, min(8, int(depth_var.get())))
    except ValueError:
        depth = 3
    search_gen += 1
    gen = search_gen
    root_path = current
    status_var.set(f"Alt klasörlerde aranıyor… (derinlik {depth})")

    def worker():
        needle = text.lower()
        results = []
        for cur, dirs, files in os.walk(root_path):
            if gen != search_gen:
                return
            rel = os.path.relpath(cur, root_path)
            d = 0 if rel == "." else rel.count(os.sep) + 1
            if d >= depth:
                dirs[:] = []
            else:
                dirs[:] = [x for x in dirs if x.lower() not in SKIP_DIRS
                           and not x.startswith((".", "$"))]
            for names, is_dir in ((dirs, True), (files, False)):
                for n in names:
                    if needle not in n.lower():
                        continue
                    full = os.path.join(cur, n)
                    try:
                        st = os.stat(full)
                        mt, sz = st.st_mtime, 0 if is_dir else st.st_size
                    except OSError:
                        continue
                    results.append(make_entry(os.path.relpath(full, root_path),
                                              full, is_dir, mt, sz, False))
            if len(results) >= 3000:
                break
        result_queue.put((gen, results))

    threading.Thread(target=worker, daemon=True).start()


def poll_results():
    global current_entries, deep_mode
    try:
        while True:
            gen, results = result_queue.get_nowait()
            if gen == search_gen:
                current_entries = results
                deep_mode = True
                apply_view()
    except queue.Empty:
        pass
    root.after(100, poll_results)


# ---------------------------------------------------------------- kenar çubuğu
side_paths = []


def rebuild_sidebar():
    side.delete(0, tk.END)
    side_paths.clear()
    for label, path in LOCATIONS.items():
        side.insert(tk.END, label)
        side_paths.append(path)
    side.insert(tk.END, APPS_LABEL)
    side_paths.append(APPS)


def on_side_click(event):
    idx = side.nearest(event.y)
    bbox = side.bbox(idx) if idx >= 0 else None
    if bbox is None or not (bbox[1] <= event.y <= bbox[1] + bbox[3]):
        return
    side.selection_clear(0, tk.END)
    side.selection_set(idx)
    navigate(side_paths[idx])


def add_folder():
    chosen = filedialog.askdirectory(title="Klasör ekle")
    if not chosen:
        return
    chosen = os.path.normpath(chosen)
    LOCATIONS[f"📂 {os.path.basename(chosen) or chosen}"] = chosen
    rebuild_sidebar()
    navigate(chosen)


# ---------------------------------------------------------------- pencere
root = tk.Tk()
root.title("Başlatıcı — Gezgin")
root.geometry("1020x640")
root.minsize(720, 420)

path_var = tk.StringVar()
search_var = tk.StringVar()
depth_var = tk.StringVar(value="3")
url_var = tk.StringVar()
status_var = tk.StringVar()
one_click_var = tk.BooleanVar(value=True)
hidden_var = tk.BooleanVar(value=False)

style = ttk.Style()
style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

# 1) Hızlı uygulama çubuğu
quick = tk.Frame(root, padx=8, pady=6)
quick.pack(fill=tk.X)
for label, exe in QUICK_APPS:
    tk.Button(quick, text=label, command=lambda x=exe: launch_app(x)).pack(side=tk.LEFT, padx=2)
tk.Button(quick, text="Chrome'da Aç", command=open_in_chrome).pack(side=tk.RIGHT, padx=(4, 0))
url_entry = tk.Entry(quick, textvariable=url_var, width=28)
url_entry.pack(side=tk.RIGHT)
url_entry.bind("<Return>", open_in_chrome)
tk.Label(quick, text="Adres:").pack(side=tk.RIGHT, padx=(10, 4))

# 2) Gezinme çubuğu
nav = tk.Frame(root, padx=8)
nav.pack(fill=tk.X)
tk.Button(nav, text="←", width=3, command=go_back).pack(side=tk.LEFT)
tk.Button(nav, text="↑", width=3, command=go_up).pack(side=tk.LEFT, padx=2)
tk.Button(nav, text="⟳", width=3, command=lambda: load(current, record=False)).pack(side=tk.LEFT)
path_entry = tk.Entry(nav, textvariable=path_var, font=("Segoe UI", 10))
path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
path_entry.bind("<Return>", go_path)

# 3) Arama / seçenekler
opts = tk.Frame(root, padx=8, pady=4)
opts.pack(fill=tk.X)
tk.Label(opts, text="Ara:").pack(side=tk.LEFT)
search_entry = tk.Entry(opts, textvariable=search_var, width=28)
search_entry.pack(side=tk.LEFT, padx=6)
search_entry.bind("<Return>", lambda e: start_deep_search() if deep_var.get() else None)
search_var.trace_add("write", apply_view)
deep_var = tk.BooleanVar(value=False)
tk.Checkbutton(opts, text="Alt klasörlerde ara (Enter)", variable=deep_var).pack(side=tk.LEFT)
tk.Label(opts, text="Derinlik:").pack(side=tk.LEFT, padx=(8, 2))
tk.Spinbox(opts, from_=1, to=8, width=3, textvariable=depth_var).pack(side=tk.LEFT)
tk.Checkbutton(opts, text="Tek tıkla aç", variable=one_click_var).pack(side=tk.RIGHT)
tk.Checkbutton(opts, text="Gizlileri göster", variable=hidden_var, command=apply_view).pack(side=tk.RIGHT)

# 4) Ana alan
body = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=4)
body.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

side_frame = tk.Frame(body)
side = tk.Listbox(side_frame, width=26, font=("Segoe UI", 10), activestyle="none",
                  exportselection=False)
side.pack(fill=tk.BOTH, expand=True)
side.bind("<ButtonRelease-1>", on_side_click)
tk.Button(side_frame, text="＋ Klasör ekle", command=add_folder).pack(fill=tk.X, pady=(4, 0))
body.add(side_frame)

tree_frame = tk.Frame(body)
tree = ttk.Treeview(tree_frame, columns=("kind", "mtime", "size"), show="tree headings",
                    selectmode="browse")
tree.heading("#0", text="Ad", command=lambda: sort_by("name"))
tree.heading("kind", text="Tür", command=lambda: sort_by("kind"))
tree.heading("mtime", text="Değiştirilme", command=lambda: sort_by("mtime"))
tree.heading("size", text="Boyut", command=lambda: sort_by("size"))
tree.column("#0", width=380, stretch=True)
tree.column("kind", width=150, stretch=False)
tree.column("mtime", width=130, stretch=False)
tree.column("size", width=80, stretch=False, anchor="e")
vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=vsb.set)
vsb.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
body.add(tree_frame, stretch="always")

tree.bind("<ButtonRelease-1>", on_click)
tree.bind("<Double-Button-1>", on_double)
tree.bind("<Return>", open_selected)
tree.bind("<BackSpace>", go_up)
tree.bind("<Alt-Left>", go_back)
tree.bind("<Button-3>", on_right_click)

menu = tk.Menu(root, tearoff=0)
menu.add_command(label="Aç", command=open_selected)
menu.add_command(label="Gezgin'de göster", command=show_in_explorer)
menu.add_command(label="Yolu kopyala", command=copy_path)

# 5) Alt butonlar + durum
btns = tk.Frame(root, padx=8, pady=4)
btns.pack(fill=tk.X)
tk.Button(btns, text="Seçiliyi Aç", command=open_selected).pack(side=tk.LEFT, padx=(0, 6))
tk.Button(btns, text="Konumda CMD Aç", command=open_cmd_here).pack(side=tk.LEFT, padx=(0, 6))
tk.Button(btns, text="Klasörü Gezgin'de Aç", command=open_folder_explorer).pack(side=tk.LEFT, padx=(0, 6))
tk.Button(btns, text="Dosya Konumunu Göster", command=show_in_explorer).pack(side=tk.LEFT)

tk.Label(root, textvariable=status_var, anchor="w", padx=10, pady=4,
         font=("Segoe UI", 8)).pack(fill=tk.X)

rebuild_sidebar()
poll_results()
start = LOCATIONS.get("🖥️ Masaüstü") or HOME
load(start)
root.mainloop()
