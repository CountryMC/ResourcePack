"""Check release overlays and the imported Veloria resource references."""

import json
from pathlib import Path


TARGET_FORMATS = {"26.3": [97, 1], "26.4": [104, 0]}


def format_version(value):
    return tuple(value) if isinstance(value, list) else (value, 0)


def validate_compatibility(root: Path):
    metadata = json.loads((root / "pack.mcmeta").read_text())
    entries = metadata["overlays"]["entries"]
    for version, number in TARGET_FORMATS.items():
        number = format_version(number)
        assert format_version(metadata["pack"]["min_format"]) <= number
        assert number <= format_version(metadata["pack"]["max_format"])
        selected = [entry for entry in entries if
                    format_version(entry["min_format"]) <= number <=
                    format_version(entry["max_format"])]
        expected = f"modelengine_{version.replace('.', '_')}"
        assert selected[-1]["directory"] == expected, version
        for stage in ("vsh", "fsh"):
            path = root / expected / f"assets/minecraft/shaders/core/entity.{stage}"
            shader = path.read_text()
            assert "#moj_import" not in shader, path
            assert "#include <minecraft:" in shader, path
            assert "layout(location = 8)" in shader, path
            assert "layout(location = 9)" in shader, path
        fragment = (root / expected / "assets/minecraft/shaders/core/entity.fsh").read_text()
        assert "executeAlphaOnlyPhase(gl_FragCoord.z, color.a)" in fragment
        assert "sampleColorForAccumulation(color)" in fragment

    def resource(identifier, folder, extension):
        namespace, name = identifier.split(":", 1)
        path = root / "assets" / namespace / folder / (name + extension)
        assert path.is_file(), f"Missing resource: {path}"
        return path

    items = sorted((root / "assets/veloria/items").glob("*.json"))
    assert len(items) == 51, f"Expected 51 Veloria items, found {len(items)}"
    for path in items:
        item = json.loads(path.read_text())["model"]
        assert item["type"] == "minecraft:model", path
        model = json.loads(resource(item["model"], "models", ".json").read_text())
        for texture in model.get("textures", {}).values():
            if not texture.startswith("#"):
                resource(texture, "textures", ".png")
    return len(items)


if __name__ == "__main__":
    count = validate_compatibility(Path(__file__).resolve().parents[1])
    print(f"Validated 26.3/26.4 overlays and {count} Veloria item/model pairs")
