# Ghid Complet Publicare Update — Euro Diag AI Pro

---

## Pas 1: Pregătirea codului sursă

### 1.1 Actualizează versiunea
Editează `core/auto_updater.py`:
```python
CURRENT_VERSION = "2.2.0"   # <-- actualizează aici
```

### 1.2 Creează fișier version.txt (ok și pentru auto-updater)
```bash
echo 2.2.0 > version.txt
```

### 1.3 Actualizează requirements.txt
```txt
httpx>=0.27.0
reportlab>=4.0.0
Pillow>=12.0.0
opencv-python>=4.9.0
pyzbar>=0.1.9
qrcode>=8.0
pyserial>=3.5
websockets>=12.0
```

### 1.4 Verifică că tot codul compilează
```bash
python -m py_compile main.py
python -m py_compile core\controller.py
python -m py_compile ui\app.py
python -m py_compile ui\builder.py
```

### 1.5 Rulează toate testele
```bash
python -m pytest tests\ -v
```
Toate cele 61+ teste trebuie să treacă.

---

## Pas 2: Compilare cu PyInstaller

### 2.1 Curăță build-uri anterioare
```bash
rm -r build dist *.spec -Force -ErrorAction SilentlyContinue
```

### 2.2 Commandă completă PyInstaller

```powershell
pyinstaller --onedir `
  --name "EuroDiagAIPro" `
  --icon "icon.ico" `
  --add-data "core;core" `
  --add-data "ui;ui" `
  --add-data "plugins;plugins" `
  --add-data "scripts;scripts" `
  --add-data "reports;reports" `
  --add-data "backups;backups" `
  --add-data "version.txt;." `
  --add-data "requirements.txt;." `
  --hidden-import "core.j2534" `
  --hidden-import "core.j2534.api" `
  --hidden-import "core.j2534.constants" `
  --hidden-import "core.j2534.types" `
  --hidden-import "core.uds" `
  --hidden-import "core.uds.client" `
  --hidden-import "core.uds.security" `
  --hidden-import "core.uds.services" `
  --hidden-import "core.vehicles" `
  --hidden-import "core.vehicles.base" `
  --hidden-import "core.vehicles.bmw" `
  --hidden-import "core.vehicles.mercedes" `
  --hidden-import "core.license_manager" `
  --hidden-import "core.dtc_database" `
  --hidden-import "core.live_data" `
  --hidden-import "core.i18n" `
  --hidden-import "PIL" `
  --hidden-import "PIL._imaging" `
  --hidden-import "cv2" `
  --hidden-import "pyzbar" `
  --hidden-import "qrcode" `
  --hidden-import "serial" `
  --hidden-import "websockets" `
  --hidden-import "httpx" `
  --hidden-import "reportlab" `
  --hidden-import "rust_core" `
  --collect-all "PIL" `
  --collect-all "cv2" `
  --noconfirm `
  main.py
```

### 2.3 Explicația parametrilor

| Parametru | Rol |
|---|---|
| `--onedir` | Un folder cu executable + `_internal/` (mai rapid, mai ușor de updatat) |
| `--name "EuroDiagAIPro"` | Numele executabilului |
| `--icon "icon.ico"` | Iconița aplicației |
| `--add-data "core;core"` | Include folderul `core/` în pachet |
| `--hidden-import` | Forțează includerea modulelor pe care PyInstaller nu le detectează automat |
| `--collect-all` | Include toate resursele pentru pachetele mari (PIL, opencv) |
| `--noconfirm` | Suprascrie output-ul existent fără întrebare |

### 2.4 Verificare build

```bash
# Testează că executabilul rulează
.\dist\EuroDiagAIPro\EuroDiagAIPro.exe --help 2>$null

# Verifică structura folderului
Get-ChildItem .\dist\EuroDiagAIPro\
# Ar trebui să conțină:
#   EuroDiagAIPro.exe
#   _internal/          (runtime Python + module)
#   core/               (codul sursă inclus)
#   ui/                 (codul sursă UI)
#   version.txt
#   plugins/
#   scripts/
```

---

## Pas 3: Testare locală a build-ului

### 3.1 Testare funcțională de bază
```bash
# Rulează din folderul dist
.\dist\EuroDiagAIPro\EuroDiagAIPro.exe
```
Verifică:
- [ ] Aplicația pornește fără erori
- [ ] Toate cele 22 tab-uri se afișează
- [ ] Modul simulare funcționează (fără DLL)
- [ ] Butonul LICENSE afișează "🔓 Free"
- [ ] Osciloscopul rulează în partea de jos

### 3.2 Testare auto-update
```bash
# Rulează și verifică butonul UPDATE
# Dacă există o versiune mai nouă pe GitHub, butonul devine verde
```

### 3.3 Testare pe mașină curată (VM)
Rulează executabilul pe o mașină **fără Python instalat** pentru a verifica că toate dependențele sunt incluse corect.

---

## Pas 4: Arhivare pentru distribuție

### 4.1 Creare arhivă ZIP
```bash
Compress-Archive -Path .\dist\EuroDiagAIPro\* -DestinationPath "EuroDiagAIPro_v2.2.0.zip"
```

### 4.2 Verificare arhivă
```bash
# Verifică dimensiunea
Get-Item "EuroDiagAIPro_v2.2.0.zip" | Select-Object Length

# Verifică conținutul
Get-ChildItem ".\EuroDiagAIPro_v2.2.0.zip"
```

### 4.3 Calcul hash (opțional, pentru integritate)
```bash
Get-FileHash "EuroDiagAIPro_v2.2.0.zip" -Algorithm SHA256
```
Salvează hash-ul — îl poți publica pe GitHub pentru verificare.

---

## Pas 5: Publicare pe GitHub

### 5.1 Creează un Release pe GitHub

Poți face asta din interfața web sau din CLI:

**Web:**
1. Mergi la `https://github.com/opencode-ai/diagnoza-ai/releases/new`
2. Tag: `v2.2.0`
3. Release title: `Euro Diag AI Pro v2.2.0`
4. Description: descrie modificările din acest release

**CLI (cu `gh`):**
```bash
gh release create v2.2.0 ^
  "EuroDiagAIPro_v2.2.0.zip#Euro Diag AI Pro v2.2.0" ^
  --title "Euro Diag AI Pro v2.2.0" ^
  --notes "Ce s-a schimbat în această versiune..."
```

### 5.2 Structure release notes example
```markdown
## Euro Diag AI Pro v2.2.0

### ✨ Noi funcționalități
- Adăugat suport pentru 20+ modele BMW/Mercedes noi
- Sistem abonament Free/Professional/Enterprise
- Instalare update direct din aplicație (buton UPDATE)

### 🛠 Îmbunătățiri
- Certificare J2534 completă: SetProgrammingVoltage, ISO-TP multi-frame
- ISO-TP cu flow control pentru răspunsuri multi-frame
- SCONFIG_LIST pentru GET_CONFIG/SET_CONFIG
- Citire VIN îmbunătățită cu timeout configurabil

### 🐛 Bugfix-uri
- ERR_BUFFER_EMPTY tratat corect în read_msgs
- Osciloscop nu mai dispare la schimbare tab
- Font-uri mărite pentru lizibilitate

### 📦 Download
- `EuroDiagAIPro_v2.2.0.zip` (SHA256: ...)
```

---

## Pas 6: Verificare auto-update (de la client)

După publicare, utilizatorii existenți:

1. Deschid aplicația → butonul UPDATE devine verde `⬇ 2.2.0`
2. Apasă UPDATE → se descarcă `EuroDiagAIPro_v2.2.0.zip` de pe GitHub
3. Progres: 0% → 100% pe buton
4. Automat: se generează script PowerShell, aplicația se închide
5. Scriptul: așteaptă 2 secunde → copiază noile fișiere → repornește aplicația

---

## Scurtătură (PowerShell script automat)

Salvează ca `build_release.ps1` în folderul proiectului:

```powershell
param(
    [Parameter(Mandatory=$true)]
    [string]$Version
)

# Clean
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue

# Build
pyinstaller --onedir --name "EuroDiagAIPro" --add-data "core;core" `
  --add-data "ui;ui" --add-data "plugins;plugins" --add-data "scripts;scripts" `
  --add-data "reports;reports" --add-data "backups;backups" `
  --add-data "version.txt;." `
  --hidden-import "core.j2534.types" --hidden-import "core.uds.client" `
  --hidden-import "core.uds.security" --hidden-import "core.uds.services" `
  --hidden-import "core.vehicles.bmw" --hidden-import "core.vehicles.mercedes" `
  --hidden-import "core.license_manager" --hidden-import "core.dtc_database" `
  --hidden-import "core.live_data" --hidden-import "core.i18n" `
  --hidden-import "PIL._imaging" --hidden-import "cv2" --hidden-import "pyzbar" `
  --hidden-import "qrcode" --hidden-import "serial" --hidden-import "websockets" `
  --collect-all "PIL" --collect-all "cv2" --noconfirm main.py

# Version file
Set-Content -Path "dist/EuroDiagAIPro/version.txt" -Value $Version

# Archive
Compress-Archive -Path "dist/EuroDiagAIPro/*" -DestinationPath "EuroDiagAIPro_v$Version.zip"

# Hash
$hash = (Get-FileHash "EuroDiagAIPro_v$Version.zip" -Algorithm SHA256).Hash
Write-Output "SHA256: $hash"
Write-Output "Release ready: EuroDiagAIPro_v$Version.zip"
```

**Folosire:**
```powershell
.\build_release.ps1 -Version "2.2.0"
```
