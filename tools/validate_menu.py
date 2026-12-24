"""Validate the glyphs shipped by the menu, without external dependencies."""
import json
from pathlib import Path
import struct


def validate_menu(root: Path):
    count = 0
    for font in (root / 'assets/politmenu/font/main_menu.json',
                 root / 'assets/minecraft/font/default.json'):
        for provider in json.loads(font.read_text(encoding='utf-8'))['providers']:
            name = provider.get('file', '')
            if provider.get('type') != 'bitmap' or name not in {
                f'politmenu:gui/{stem}.png'
                for stem in ('links_menu', 'warps_menu', 'rtp_menu', 'main_menu', 'money_menu', 'mechanics_menu', 'nav_money', 'nav_main', 'nav_mechanics')
            }:
                continue
            namespace, relative = name.split(':', 1)
            path = root / 'assets' / namespace / 'textures' / relative
            header = path.read_bytes()[:24]
            if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR':
                raise ValueError(f'Некорректный PNG: {path}')
            width, height = struct.unpack('>II', header[16:24])
            rows = provider['chars']
            columns = len(rows[0])
            if not columns or any(len(row) != columns for row in rows):
                raise ValueError(f'Некорректная сетка глифов: {font}')
            if width % columns or height % len(rows):
                raise ValueError(f'Размер PNG не соответствует сетке глифов: {path}')
            glyph_width, glyph_height = width // columns, height // len(rows)
            if max(glyph_width, glyph_height) > 256:
                raise ValueError(f'Глиф {name}: {glyph_width}×{glyph_height}; лимит Minecraft — 256×256')
            if glyph_width * provider['height'] / glyph_height != 176:
                raise ValueError(f'Неверная ширина меню: {name}')
            if provider['height'] != 208 or provider['ascent'] != 89:
                raise ValueError(f'Неверное выравнивание меню: {name}')
            count += 1
    if count != 18:
        raise ValueError(f'Ожидалось 18 провайдеров меню в двух шрифтах, найдено {count}')
    return count


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    print(f'Проверено провайдеров меню: {validate_menu(root)}')
