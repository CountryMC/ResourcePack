#!/usr/bin/env python3
"""Wrap the existing rank gems as centered inventory item textures and models."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RANKS = [('imperor', 'Император'), ('graf', 'Граф'), ('vicont', 'Виконт'),
         ('baron', 'Барон'), ('lord', 'Лорд'), ('tsar', 'Царь'), ('knyaz', 'Князь'),
         ('customp', 'Кастомная привилегия')]


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    preview = Image.new('RGB', (len(RANKS) * 128, 160), '#28282d')
    draw = ImageDraw.Draw(preview)
    for index, (name, label) in enumerate(RANKS):
        source = Image.open(ROOT / f'assets/minecraft/textures/icons/{name}.png').convert('RGBA')
        assert source.width <= 16 and source.height <= 16
        texture = Image.new('RGBA', (16, 16))
        texture.alpha_composite(source, ((16-source.width)//2, (16-source.height)//2))
        target = ROOT / f'assets/politmenu/textures/item/privileges/{name}.png'
        target.parent.mkdir(parents=True, exist_ok=True)
        texture.save(target)
        write_json(ROOT / f'assets/politmenu/models/item/privileges/{name}.json', {
            'parent': 'minecraft:item/generated',
            'textures': {'layer0': f'politmenu:item/privileges/{name}'}})
        preview.paste(texture.resize((96, 96), Image.NEAREST), (index*128+16, 8),
                      texture.resize((96, 96), Image.NEAREST))
        draw.text((index*128+12, 112), name, fill='white')
        draw.text((index*128+12, 132), str(10101+index), fill='#b9b9c9')
    for relative, modern in [('assets/minecraft/items/echo_shard.json', True),
                             ('assets/minecraft/models/item/echo_shard.json', False)]:
        path = ROOT / relative
        data = json.loads(path.read_text())
        entries = data['model']['entries'] if modern else data['overrides']
        def number(entry):
            return entry['threshold'] if modern else entry['predicate']['custom_model_data']
        entries[:] = [entry for entry in entries if not 10101 <= number(entry) <= 10101 + len(RANKS)]
        for index, (name, _) in enumerate(RANKS):
            model = f'politmenu:item/privileges/{name}'
            entries.append({'threshold': 10101+index, 'model': {'type': 'minecraft:model', 'model': model}}
                           if modern else {'predicate': {'custom_model_data': 10101+index}, 'model': model})
        entries.append({'threshold': 10101 + len(RANKS), 'model': {'type': 'minecraft:model', 'model': 'minecraft:item/echo_shard'}}
                       if modern else {'predicate': {'custom_model_data': 10101 + len(RANKS)}, 'model': 'minecraft:item/echo_shard'})
        entries.sort(key=number)
        write_json(path, data)
    (ROOT / 'previews').mkdir(exist_ok=True)
    preview.save(ROOT / 'previews/privilege-items.png')


if __name__ == '__main__':
    main()
