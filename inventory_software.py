import csv
import json
import os
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


def normalize_entry(raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    name = (raw.get("DisplayName") or "").strip()
    if not name:
        return None

    return {
        "name": name,
        "version": (raw.get("DisplayVersion") or "").strip(),
        "publisher": (raw.get("Publisher") or "").strip(),
        "install_date": (raw.get("InstallDate") or "").strip(),
    }


def list_windows_installed_apps() -> List[Dict[str, Any]]:
    try:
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
        return []

    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        return []

    if isinstance(data, dict):
        data = [data]

    return [normalize_entry(item) for item in data if isinstance(item, dict)]


def write_outputs(output_dir: Path, apps: List[Dict[str, Any]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"inventory_{timestamp}.json"
    csv_path = output_dir / f"inventory_{timestamp}.csv"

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

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "version", "publisher", "install_date"])
        writer.writeheader()
        for app in apps:
            writer.writerow(app)

    print(f"Created inventory JSON: {json_path}")
    print(f"Created inventory CSV: {csv_path}")


def main() -> int:
    if platform.system() != "Windows":
        print("This script is intended for Windows. Run it on the target client machine.")
        return 1

    apps = list_windows_installed_apps()
    output_dir = Path(__file__).resolve().parent / "archive"
    write_outputs(output_dir, [app for app in apps if app is not None])
    return 0


if __name__ == "__main__":
    main()
