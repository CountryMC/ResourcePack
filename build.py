#!/usr/bin/env python3
"""Сборка ресурспака в dist/resource-pack.zip без внешних зависимостей."""

import argparse
import json
from pathlib import Path
from shutil import copy2
from zipfile import ZIP_DEFLATED, ZipFile

from tools.validate_menu import validate_menu


def main():
    parser = argparse.ArgumentParser(description="Build the resource-pack archive.")
    parser.add_argument("--no-copy", action="store_true",
                        help="Build only; skip copying into Minecraft/resourcepacks.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    validate_menu(root)
    metadata = json.loads((root / "pack.mcmeta").read_text(encoding="utf-8"))
    sources = [root / "pack.mcmeta", root / "assets"]
    sources.extend(
        root / entry["directory"]
        for entry in metadata.get("overlays", {}).get("entries", [])
    )
    for source in sources:
        if not source.exists():
            raise SystemExit(f"Не найден обязательный файл или каталог: {source}")
    sources.extend(
        root / name for name in ("pack.png", "readme.yml") if (root / name).is_file()
    )
    files = sorted({
        path
        for source in sources
        for path in (source.rglob("*") if source.is_dir() else [source])
        if path.is_file()
    })

    output = root / "dist" / "test.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, arcname=path.relative_to(root).as_posix())
    print(f"Готово: {output} ({len(files)} файлов, {output.stat().st_size:,} байт)")
    if args.no_copy:
        return
    resourcepacks = Path("/home/azzztec/Minecraft/resourcepacks")
    resourcepacks.mkdir(parents=True, exist_ok=True)
    destination = resourcepacks / output.name
    copy2(output, destination)
    print(f"Скопировано: {destination}")


if __name__ == "__main__":
    main()
