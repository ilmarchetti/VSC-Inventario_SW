"""Versione didattica del programma per imparare Python.

Questo file è pensato come versione più lunga e spiegata in italiano,
per aiutarti a capire cosa fa ogni riga del programma.

Idea generale:
1. chiediamo a Windows quali programmi sono installati
2. prendiamo solo i dati che ci interessano
3. li salviamo in un file JSON e in un file CSV
"""

# -------------------------------------------------------------------
# 1. IMPORTARE LE LIBRERIE DI CUI ABBIAMO BISOGNO
# -------------------------------------------------------------------
# Le librerie sono raccolte di funzioni già scritte da altre persone.
# In questo modo non dobbiamo reinventare tutto da zero.

import csv
import json
import platform
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


# -------------------------------------------------------------------
# 2. DEFINIRE UNA FUNZIONE PER PULIRE I DATI
# -------------------------------------------------------------------
# Quando Windows ci restituisce le informazioni sui programmi installati,
# alcuni dati potrebbero essere vuoti o mancanti.
# Per questo facciamo una funzione che pulisce ogni record.

def normalize_entry(raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Trasforma un record grezzo in un dizionario più semplice e ordinato."""

    # Prendiamo il nome del programma.
    # raw.get("DisplayName") cerca la chiave "DisplayName" dentro il dizionario.
    # Se non esiste, restituisce None.
    # Con or "" diciamo: se è None, usa una stringa vuota.
    name = (raw.get("DisplayName") or "").strip()

    # Se il nome è vuoto, non ha senso tenere questo record.
    if not name:
        return None

    # Creiamo un nuovo dizionario con solo i dati che ci servono.
    # In questo modo il programma è più chiaro e più facile da usare.
    cleaned_entry = {
        "name": name,
        "version": (raw.get("DisplayVersion") or "").strip(),
        "publisher": (raw.get("Publisher") or "").strip(),
        "install_date": (raw.get("InstallDate") or "").strip(),
    }

    # Restituiamo il dizionario pulito.
    return cleaned_entry


# -------------------------------------------------------------------
# 3. RILEVARE I PROGRAMMI INSTALLATI SU WINDOWS
# -------------------------------------------------------------------
# Per ottenere i programmi installati, usiamo PowerShell.
# PowerShell è uno strumento di Windows che può leggere il registro di sistema.
# Il registro contiene molte informazioni, tra cui i programmi installati.

def list_windows_installed_apps() -> List[Dict[str, Any]]:
    """Restituisce la lista dei programmi installati usando PowerShell."""

    try:
        # subprocess.check_output esegue un comando esterno.
        # In questo caso il comando esterno è PowerShell.
        # La lista di stringhe contiene:
        # - il nome del programma da eseguire: powershell
        # - -NoProfile: evita di caricare profili personalizzati
        # - -Command: indica che vogliamo eseguire un comando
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
        # Se per esempio PowerShell non è disponibile o il comando fallisce,
        # il programma non deve crashare. Restituiamo una lista vuota.
        return []

    try:
        # json.loads trasforma una stringa JSON in un oggetto Python.
        data = json.loads(output)
    except json.JSONDecodeError:
        # Se il testo restituito non è valido JSON, non possiamo lavorarlo.
        return []

    # PowerShell può restituire un singolo oggetto oppure una lista di oggetti.
    # Se è un singolo dizionario, lo trasformiamo in una lista con un solo elemento.
    if isinstance(data, dict):
        data = [data]

    # Per ogni elemento della lista, puliamo i dati.
    cleaned_apps = []
    for item in data:
        if isinstance(item, dict):
            cleaned_item = normalize_entry(item)
            if cleaned_item is not None:
                cleaned_apps.append(cleaned_item)

    return cleaned_apps


# -------------------------------------------------------------------
# 4. SALVARE I DATI IN FILE
# -------------------------------------------------------------------
# Una volta raccolti i dati, li salviamo in modo che possano essere usati
# in futuro. In questo programma li salviamo in due formati:
# - JSON: più leggibile e adatto a dati strutturati
# - CSV: più semplice da aprire con Excel o fogli di calcolo

def write_outputs(output_dir: Path, apps: List[Dict[str, Any]]) -> None:
    """Crea un file JSON e un file CSV con la lista delle applicazioni."""

    # Creiamo la cartella archive se non esiste già.
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generiamo un nome unico con data e ora.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"inventory_{timestamp}.json"
    csv_path = output_dir / f"inventory_{timestamp}.csv"

    # Scriviamo il file JSON.
    with json_path.open("w", encoding="utf-8") as handle:
        payload = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "apps": apps,
        }
        json.dump(payload, handle, indent=2)

    # Scriviamo il file CSV.
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "version", "publisher", "install_date"])
        writer.writeheader()
        for app in apps:
            writer.writerow(app)

    # Stampiamo a schermo i percorsi dei file creati.
    print(f"Created inventory JSON: {json_path}")
    print(f"Created inventory CSV: {csv_path}")


# -------------------------------------------------------------------
# 5. FUNZIONE PRINCIPALE DEL PROGRAMMA
# -------------------------------------------------------------------
# Questa è la funzione che coordina tutto.
# È il punto di partenza del programma.

def main() -> int:
    """Esegue l'intero processo di inventario software."""

    # Controlliamo che il sistema sia Windows.
    # Se non lo è, il programma non può leggere il registro come vogliamo.
    if platform.system() != "Windows":
        print("This script is intended for Windows. Run it on the target client machine.")
        return 1

    # Chiediamo a Windows la lista dei programmi installati.
    apps = list_windows_installed_apps()

    # Definiamo la cartella dove salvare i file.
    output_dir = Path(__file__).resolve().parent / "archive"

    # Salviamo i dati.
    write_outputs(output_dir, apps)
    return 0


# -------------------------------------------------------------------
# 6. ESEGUIRE IL PROGRAMMA
# -------------------------------------------------------------------
# Questa condizione serve per far partire il programma solo quando lo eseguiamo direttamente.
# Se questo file venisse importato da un altro script, main() non si avvierebbe automaticamente.
if __name__ == "__main__":
    main()
