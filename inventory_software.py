"""Script semplice per creare un inventario del software installato su Windows.

Questa versione è pensata per studiare Python in modo pratico:
- leggendo il codice in ordine
- capendo ogni funzione
- osservando come i dati vengono trasformati e salvati
"""

import csv
import json
import platform
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


# Questa funzione riceve un record grezzo e lo trasforma in un dizionario pulito.
# È utile perché il registro di Windows restituisce dati in un formato non sempre uniforme.
def normalize_entry(raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    # Prendiamo il nome del programma e rimuoviamo spazi vuoti all'inizio e alla fine.
    name = (raw.get("DisplayName") or "").strip()

    # Se il nome è assente, il record non ci interessa: restituiamo None.
    if not name:
        return None

    # Costruiamo un dizionario con i campi che vogliamo conservare.
    return {
        "name": name,
        "version": (raw.get("DisplayVersion") or "").strip(),
        "publisher": (raw.get("Publisher") or "").strip(),
        "install_date": (raw.get("InstallDate") or "").strip(),
    }


# Questa funzione cerca i programmi installati sul computer Windows.
# Usa PowerShell per interrogare il registro di sistema e ottenere i dati in formato JSON.
def list_windows_installed_apps() -> List[Dict[str, Any]]:
    try:
        # subprocess.check_output esegue un comando esterno e restituisce l'output come testo.
        # Qui stiamo chiamando PowerShell con un comando che legge il registro delle applicazioni.
        output = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                r"Get-ItemProperty HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\* , "
                r"HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\* | "
                "Select-Object DisplayName, DisplayVersion, Publisher, InstallDate | "
                "Where-Object { $_.DisplayName } | ConvertTo-Json -Depth 3",
            ],
            text=True,
            stderr=subprocess.STDOUT,
        )
    except Exception:
        # Se qualcosa va storto, restituiamo una lista vuota per evitare crash.
        return []

    try:
        # json.loads trasforma una stringa JSON in un oggetto Python.
        data = json.loads(output)
    except json.JSONDecodeError:
        # Se il comando non restituisce un JSON valido, torniamo vuoto.
        return []

    # Se PowerShell restituisce un singolo oggetto, lo trasformiamo in una lista.
    if isinstance(data, dict):
        data = [data]

    # Per ogni elemento valido, applichiamo normalize_entry e teniamo solo quelli utili.
    return [normalize_entry(item) for item in data if isinstance(item, dict)]


# Questa funzione salva i dati raccolti in due formati: JSON e CSV.
# È utile perché così puoi avere sia una versione leggibile che una versione tabellare.
def write_outputs(output_dir: Path, apps: List[Dict[str, Any]]) -> None:
    # Creiamo la cartella dove mettere gli archivi, se non esiste già.
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generiamo un nome unico per il file usando la data e l'ora corrente.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"inventory_{timestamp}.json"
    csv_path = output_dir / f"inventory_{timestamp}.csv"

    # Scriviamo il file JSON con alcuni dati di contesto sul sistema.
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "generated_at": datetime.now().isoformat(timespec="seconds"),
                "system": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "apps": apps,
            },
            handle,
            indent=2,
        )

    # Scriviamo anche il file CSV con una riga per ogni applicazione.
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "version", "publisher", "install_date"])
        writer.writeheader()
        for app in apps:
            writer.writerow(app)

    # Stampiamo a schermo dove sono stati salvati i file.
    print(f"Created inventory JSON: {json_path}")
    print(f"Created inventory CSV: {csv_path}")


# Funzione principale: coordina tutto il programma.
def main() -> int:
    # Controlliamo se stiamo eseguendo lo script su Windows.
    if platform.system() != "Windows":
        print("This script is intended for Windows. Run it on the target client machine.")
        return 1

    # Raccogliamo la lista delle applicazioni installate.
    apps = list_windows_installed_apps()

    # Prendiamo la cartella dove salvare gli archivi, che è la sottocartella archive.
    output_dir = Path(__file__).resolve().parent / "archive"

    # Salviamo il risultato, rimuovendo eventuali elementi vuoti.
    write_outputs(output_dir, [app for app in apps if app is not None])
    return 0


# Questa parte serve a far eseguire main() solo quando lo script viene avviato direttamente.
if __name__ == "__main__":
    main()
