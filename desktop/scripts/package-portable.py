#!/usr/bin/env python3
"""Membuat bundle portabel PS Rental Hub untuk Windows dan Linux.

Bundle memuat:
  - runtime Deno (dari vendor/win atau vendor/linux)
  - server Next.js standalone (next-apps/client + next-apps/admin)
  - launcher + halaman konfigurasi
"""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORTABLE = ROOT / "desktop" / "portable"
NEXT_APPS = ROOT / "desktop" / "next-apps"
DIST = ROOT / "desktop" / "dist"
FILES = ["launcher.js", "config-server.js", "README.md"]


def stage(target: Path, deno_name: str, deno_binary: Path, start_name: str) -> None:
    if target.exists():
        shutil.rmtree(target)
    (target / "next" / "client").parent.mkdir(parents=True, exist_ok=True)
    (target / "next" / "admin").parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(NEXT_APPS / "client", target / "next" / "client")
    shutil.copytree(NEXT_APPS / "admin", target / "next" / "admin")
    shutil.copy2(deno_binary, target / deno_name)
    (target / deno_name).chmod(0o755)
    for name in FILES:
        shutil.copy2(PORTABLE / name, target / name)
    shutil.copy2(ROOT / "desktop" / "electron" / "config.html", target / "config.html")
    shutil.copy2(PORTABLE / start_name, target / start_name)
    if start_name.endswith(".sh"):
        (target / start_name).chmod(0o755)


def make_zip(stage_dir: Path, archive: Path, root_name: str = "PS-Rental-Hub-Portable") -> None:
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(stage_dir.rglob("*")):
            if path.is_file():
                relative = path.relative_to(stage_dir)
                zf.write(path, f"{root_name}/{relative.as_posix()}")


def main() -> None:
    DIST.mkdir(parents=True, exist_ok=True)
    win_stage = DIST / "stage-windows"
    linux_stage = DIST / "stage-linux"
    stage(win_stage, "deno.exe", PORTABLE / "vendor" / "win" / "deno.exe", "start.bat")
    stage(linux_stage, "deno", PORTABLE / "vendor" / "linux" / "deno", "start.sh")
    make_zip(win_stage, DIST / "PS-Rental-Hub-Portable-Windows.zip")
    make_zip(linux_stage, DIST / "PS-Rental-Hub-Portable-Linux.zip")
    print(f"Windows: {DIST / 'PS-Rental-Hub-Portable-Windows.zip'}")
    print(f"Linux:   {DIST / 'PS-Rental-Hub-Portable-Linux.zip'}")


if __name__ == "__main__":
    main()
