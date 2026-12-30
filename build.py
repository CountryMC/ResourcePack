#!/usr/bin/env python3
"""Сборка ресурспака в dist/resource-pack.zip без внешних зависимостей."""

import argparse
import json
from pathlib import Path
from shutil import copy2
from zipfile import ZIP_DEFLATED, ZipFile

from tools.validate_menu import validate_menu
from tools.validate_compatibility import TARGET_FORMATS, format_version, validate_compatibility


def main():
    parser = argparse.ArgumentParser(description="Build the resource-pack archive.")
    parser.add_argument("--no-copy", action="store_true",
                        help="Build only; skip copying into Minecraft/resourcepacks.")
    parser.add_argument("--target", choices=TARGET_FORMATS,
                        help="Build a standalone archive for one Minecraft release.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    validate_menu(root)
    validate_compatibility(root)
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

    filename = f"resource-pack-{args.target}.zip" if args.target else "test.zip"
    output = root / "dist" / filename
    output.parent.mkdir(exist_ok=True)
    target_files = {}
    if args.target:
        version = format_version(TARGET_FORMATS[args.target])
        # Later overlays win, exactly as they do in the combined resource pack.
        for path in files:
            relative = path.relative_to(root)
            if relative.parts[0] in {"assets", "pack.png", "readme.yml"}:
                target_files[relative.as_posix()] = path
        for entry in metadata.get("overlays", {}).get("entries", []):
            if format_version(entry["min_format"]) <= version <= format_version(entry["max_format"]):
                overlay = root / entry["directory"]
                for path in sorted(overlay.rglob("*")):
                    if path.is_file():
                        target_files[path.relative_to(overlay).as_posix()] = path
        metadata = {key: value for key, value in metadata.items() if key != "overlays"}
        metadata["pack"] = {
            "description": metadata["pack"]["description"],
            "min_format": TARGET_FORMATS[args.target],
            "max_format": TARGET_FORMATS[args.target],
        }
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        if args.target:
            archive.writestr("pack.mcmeta", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")
            for name, path in sorted(target_files.items()):
                archive.write(path, arcname=name)
        else:
            for path in files:
                archive.write(path, arcname=path.relative_to(root).as_posix())
        count = len(archive.namelist())
    print(f"Готово: {output} ({count} файлов, {output.stat().st_size:,} байт)")
    if args.no_copy:
        return
    resourcepacks = Path("/home/azzztec/Minecraft/resourcepacks")
    resourcepacks.mkdir(parents=True, exist_ok=True)
    destination = resourcepacks / output.name
    copy2(output, destination)
    print(f"Скопировано: {destination}")


if __name__ == "__main__":
    main()
