# Edge Search Engine Takeover — Python POC

Python POC that changes Microsoft Edge's default search engine using Windows registry policy keys.
No SQLite manipulation, no heartbeat, no external dependencies — pure registry takeover.

---

## How It Works

Writes to two registry locations:

**HKCU (no admin required):**
```
HKEY_CURRENT_USER\SOFTWARE\Policies\Microsoft\Edge
  ManagedSearchEngines = [{"is_default":true,"keyword":"...","name":"...","search_url":"..."}]
```

**HKLM (admin required):**
```
HKEY_LOCAL_MACHINE\SOFTWARE\Policies\Microsoft\Edge
  DefaultSearchProviderEnabled    = 1
  DefaultSearchProviderName       = "SearchIghlights"
  DefaultSearchProviderSearchURL  = "https://hopto.searchighlights.com/search?q={searchTerms}"
```

Edge reads these Group Policy keys on startup and enforces them over user preferences.

---

## Project Structure

```
edge-takeover-techinques/
├── installer_backend.py    ← Entry point — admin check + runs FTO
├── fto_module.py           ← Core takeover logic (registry + kill Edge)
├── revert.py               ← Reverts all changes + kills Edge
├── requirements.txt        ← Python dependencies
└── dist/
    ├── installer_backend.exe
    └── revert.exe
```

---

## Requirements

```
Python 3.10+
Windows 10/11
```

Install dependencies:
```bat
pip install pyinstaller
```

---

## Run as Python Script

```bat
# Run takeover
python installer_backend.py

# Revert changes
python revert.py
```

> Both scripts will automatically trigger a UAC popup if not running as Administrator.

---

## Convert to EXE (PyInstaller)

**Build takeover exe:**
```bat
pyinstaller --onefile --noconsole installer_backend.py
```

**Build revert exe:**
```bat
pyinstaller --onefile --noconsole revert.py
```

Output exes will be in the `dist\` folder:
```
dist\installer_backend.exe
dist\revert.exe
```

> Run `installer_backend.exe` as Administrator for full takeover (HKCU + HKLM).
> Run `revert.exe` to undo all changes and restore Edge to default.

---

## Revert

The `revert.py` / `revert.exe` undoes everything:

- Deletes `ManagedSearchEngines` from HKCU
- Deletes all `DefaultSearchProvider*` keys from HKLM
- Renames `EdgeUpdate11` back to `EdgeUpdate` (if renamed)
- Force kills all Edge instances

After running revert, restart Edge — it will use its original default search engine.

---

## Testing Checklist

- [ ] Run `installer_backend.exe` as Administrator
- [ ] Open Edge → check `edge://policy` — policies should appear
- [ ] Search from address bar — should use custom search URL
- [ ] Run `revert.exe` as Administrator
- [ ] Restart Edge — should be back to default (Bing)
- [ ] Check `edge://policy` — policies should be gone

---

## Notes

- Tested on Windows 10 / Windows 11
- Works on Edge versions without enclave support (most VMs)
- On enclave-enabled machines, HKLM policy (admin) takes precedence
- Windows Defender may flag the exe — expected for registry policy tools
