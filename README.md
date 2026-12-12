# Script Launcher & File Explorer / Script Başlatıcı & Dosya Gezgini

🇬🇧 [English](#-english) · 🇹🇷 [Türkçe](#-türkçe)

---

## 🇬🇧 English

A small Windows desktop tool (Python + Tkinter) that works like a lightweight File Explorer with a built-in launcher. Browse your folders, click a file to open it, run code files in several languages, and start apps like Chrome, Excel and Word, all from one window.

### Features

- **Explorer-style browsing**: folders and files in one list with Name, Type, Modified and Size columns. Click a column header to sort.
- **Navigation**: Back (←), Up (↑), Refresh (⟳) and an editable path bar. Press Enter in the path bar to jump to a path.
- **Sidebar**: Desktop, Documents, Downloads, Pictures, your user folder and every drive (C:, D:, …). Use **＋ Klasör ekle** to add any folder of your own.
- **Opens any file** with its default Windows app: Excel, Word, PowerPoint, text, PDF, images, `.exe` and so on.
- **Runs code files** in a new `cmd` window (see the table below).
- **Quick-launch bar**: Chrome, Edge, Excel, Word, PowerPoint, Notepad, Calculator, Paint and CMD.
- **Chrome address box**: type a site and press Enter to open it in Chrome (falls back to your default browser if Chrome is not installed).
- **Start Menu apps**: the *Uygulamalar (Başlat Menüsü)* entry in the sidebar lists installed programs. Click one to start it.
- **Search**: the search box filters the current folder instantly. Tick *Alt klasörlerde ara* and press Enter to search subfolders too (depth is adjustable, up to 8).
- **Right-click menu**: Open, Show in Explorer, Copy path.
- Scanning of subfolders runs in a background thread, so the window stays responsive.

### Requirements

- Windows 10 or 11
- Python 3.8 or newer (the standard Windows installer already includes Tkinter)
- No extra pip packages

Optional tools, only needed for the languages you want to run:

| Language | Needed tool |
|---|---|
| Python | `py` or `python` |
| JavaScript | `node` |
| Ruby | `ruby` |
| C | `gcc` or `clang` |
| C++ | `g++` or `clang++` |
| C# | `dotnet` or `csc` |
| Rust | `cargo` or `rustc` |

### Run

```bat
py baslatici-kisayol.py
```

or

```bat
python baslatici-kisayol.py
```
### Install

```bat
Baslatici.exe
```


### How code files are run

| Extension | What happens |
|---|---|
| `.py` | `py file.py` |
| `.js` | `node file.js` |
| `.rb` | `ruby file.rb` |
| `.c` | compiled with `gcc` / `clang`, then the program is run |
| `.cpp`, `.cc` | compiled with `g++` / `clang++`, then the program is run |
| `.cs` | `dotnet run` if the folder has a `.csproj`; otherwise `csc`; otherwise `dotnet run file.cs` (needs .NET 10 or newer) |
| `.rs` | `cargo run` if a `Cargo.toml` is found in the folder or a parent (up to 5 levels); otherwise `rustc` |

- Compiled `.exe` files are written to `%TEMP%\kisayol_build`, so your project folders stay clean.
- The `cmd` window stays open after the program finishes, so you can read the output or any compile errors.
- If a required tool is missing, the launcher tells you which one.

### Usage tips

| Action | How |
|---|---|
| Open a folder / file | Click it (or double-click if *Tek tıkla aç* is off) |
| Open the selected item | `Enter` |
| Go up one folder | `Backspace` or the ↑ button |
| Go back | `Alt` + `←` or the ← button |
| Open a CMD window in the current folder | **Konumda CMD Aç** |
| Open the current folder in Windows Explorer | **Klasörü Gezgin'de Aç** |
| Show the selected file in Windows Explorer | **Dosya Konumunu Göster** |

> **Note:** With **Tek tıkla aç** (single-click open) turned on, one click opens any file, including `.exe` files and scripts. Turn it off if you want to double-click instead.

### Good to know

- Windows only (it uses `os.startfile`, `cmd.exe` and the Windows registry).
- Hidden and system files are not shown unless you tick *Gizlileri göster*.
- Subfolder search skips heavy or system folders such as `Windows`, `Program Files`, `AppData`, `node_modules`, `__pycache__`, `venv`, `target`, `bin`, `obj`, `dist` and `build`. Results are capped at 3000.
- Start Menu apps are read from the `.lnk` / `.url` shortcuts in the user and system Start Menu folders. Uninstall entries are hidden.

### Troubleshooting

- **"... bulunamadı" / tool not found:** install the tool (for example Node.js or MinGW-w64 for `gcc`) and make sure it is in your `PATH`, then restart the launcher.
- **A folder says access denied:** Windows does not allow your user to read it. Run the launcher as administrator or pick another folder.
- **Chrome button does nothing:** Chrome may not be installed or registered. Use the Start Menu list or your default browser instead.

---

## 🇹🇷 Türkçe

Windows için küçük bir masaüstü aracı (Python + Tkinter). Hafif bir Dosya Gezgini gibi çalışır ve içinde başlatıcı vardır. Klasörlerinde gezinir, bir dosyaya tıklayıp açar, farklı dillerdeki kod dosyalarını çalıştırır, Chrome, Excel ve Word gibi uygulamaları tek pencereden başlatırsın.

### Özellikler

- **Gezgin tarzı gezinme**: klasörler ve dosyalar tek listede; Ad, Tür, Değiştirilme ve Boyut sütunları var. Sütun başlığına tıklayarak sıralayabilirsin.
- **Gezinme**: Geri (←), Yukarı (↑), Yenile (⟳) ve düzenlenebilir bir yol çubuğu. Yol çubuğuna yazıp Enter'a basarak istediğin yola gidebilirsin.
- **Kenar çubuğu**: Masaüstü, Belgeler, İndirilenler, Resimler, kullanıcı klasörü ve tüm sürücüler (C:, D:, …). **＋ Klasör ekle** ile istediğin klasörü ekleyebilirsin.
- **Her dosyayı açar**: Excel, Word, PowerPoint, metin, PDF, resim, `.exe` vb. Windows'taki varsayılan uygulamayla açılır.
- **Kod dosyalarını çalıştırır**: yeni bir `cmd` penceresinde (aşağıdaki tabloya bak).
- **Hızlı başlatma çubuğu**: Chrome, Edge, Excel, Word, PowerPoint, Not Defteri, Hesap Makinesi, Paint ve CMD.
- **Chrome adres kutusu**: bir site yazıp Enter'a basınca Chrome'da açılır (Chrome kurulu değilse varsayılan tarayıcı kullanılır).
- **Başlat Menüsü uygulamaları**: kenar çubuğundaki *Uygulamalar (Başlat Menüsü)* kurulu programları listeler. Birine tıklayınca açılır.
- **Arama**: arama kutusu bulunduğun klasörü anında filtreler. *Alt klasörlerde ara* kutusunu işaretleyip Enter'a basarsan alt klasörlerde de arar (derinlik 8'e kadar ayarlanabilir).
- **Sağ tık menüsü**: Aç, Gezgin'de göster, Yolu kopyala.
- Alt klasör taraması arka planda çalışır, bu yüzden pencere donmaz.

### Gereksinimler

- Windows 10 veya 11
- Python 3.8 veya üstü (standart Windows kurulumunda Tkinter zaten gelir)
- Ek pip paketi gerekmez

İsteğe bağlı araçlar, sadece çalıştırmak istediğin diller için gerekir:

| Dil | Gerekli araç |
|---|---|
| Python | `py` veya `python` |
| JavaScript | `node` |
| Ruby | `ruby` |
| C | `gcc` veya `clang` |
| C++ | `g++` veya `clang++` |
| C# | `dotnet` veya `csc` |
| Rust | `cargo` veya `rustc` |

### Çalıştırma

```bat
py baslatici-kisayol.py
```

veya

```bat
py baslatici-kisayol.py
```
### Kur

```bat
Baslatici.exe
```



### Kod dosyaları nasıl çalışır

| Uzantı | Ne olur |
|---|---|
| `.py` | `py dosya.py` |
| `.js` | `node dosya.js` |
| `.rb` | `ruby dosya.rb` |
| `.c` | `gcc` / `clang` ile derlenir, sonra program çalıştırılır |
| `.cpp`, `.cc` | `g++` / `clang++` ile derlenir, sonra program çalıştırılır |
| `.cs` | Klasörde `.csproj` varsa `dotnet run`; yoksa `csc`; o da yoksa `dotnet run dosya.cs` (.NET 10 veya üstü gerekir) |
| `.rs` | Klasörde veya üst klasörlerde (5 seviyeye kadar) `Cargo.toml` varsa `cargo run`; yoksa `rustc` |

- Derlenen `.exe` dosyaları `%TEMP%\kisayol_build` klasörüne yazılır, böylece proje klasörlerin temiz kalır.
- Program bittikten sonra `cmd` penceresi açık kalır; çıktıyı veya derleme hatalarını okuyabilirsin.
- Gerekli araç kurulu değilse başlatıcı hangisinin eksik olduğunu söyler.

### Kullanım ipuçları

| İşlem | Nasıl |
|---|---|
| Klasör / dosya açma | Tıkla (*Tek tıkla aç* kapalıysa çift tıkla) |
| Seçili öğeyi açma | `Enter` |
| Bir üst klasöre çıkma | `Backspace` veya ↑ butonu |
| Geri gitme | `Alt` + `←` veya ← butonu |
| Bulunduğun klasörde CMD açma | **Konumda CMD Aç** |
| Bulunduğun klasörü Windows Gezgini'nde açma | **Klasörü Gezgin'de Aç** |
| Seçili dosyayı Windows Gezgini'nde gösterme | **Dosya Konumunu Göster** |

> **Not:** **Tek tıkla aç** açıkken tek bir tıklama her dosyayı açar; buna `.exe` dosyaları ve betikler de dahildir. Çift tıklamayı tercih ediyorsan bu kutuyu kapat.

### Bilinmesi gerekenler

- Sadece Windows'ta çalışır (`os.startfile`, `cmd.exe` ve Windows kayıt defterini kullanır).
- Gizli ve sistem dosyaları, *Gizlileri göster* işaretlenmedikçe görünmez.
- Alt klasör araması `Windows`, `Program Files`, `AppData`, `node_modules`, `__pycache__`, `venv`, `target`, `bin`, `obj`, `dist` ve `build` gibi ağır veya sistem klasörlerini atlar. Sonuçlar 3000 ile sınırlıdır.
- Başlat Menüsü uygulamaları, kullanıcı ve sistem Başlat Menüsü klasörlerindeki `.lnk` / `.url` kısayollarından okunur. Kaldırma (uninstall) kısayolları gizlenir.

### Sorun giderme

- **"... bulunamadı" / araç bulunamadı:** aracı kur (örneğin Node.js veya `gcc` için MinGW-w64), `PATH`'e eklendiğinden emin ol ve başlatıcıyı yeniden aç.
- **Bir klasör "erişim yok" diyor:** Windows kullanıcının o klasörü okumasına izin vermiyor. Başlatıcıyı yönetici olarak çalıştır veya başka bir klasör seç.
- **Chrome butonu bir şey yapmıyor:** Chrome kurulu veya kayıtlı olmayabilir. Başlat Menüsü listesini veya varsayılan tarayıcını kullan.
