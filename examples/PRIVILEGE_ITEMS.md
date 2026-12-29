# Privilege inventory items

Use `ECHO_SHARD` with the following `CustomModelData` values:

| Rank | Texture name | CustomModelData |
| --- | --- | --- |
| Император | imperor | 10101 |
| Граф | graf | 10102 |
| Виконт | vicont | 10103 |
| Барон | baron | 10104 |
| Лорд | lord | 10105 |
| Царь | tsar | 10106 |
| Князь | knyaz | 10107 |
| Кастомная привилегия | customp | 10108 |

For a DeluxeMenus item, for example:

```yaml
imperor:
  material: ECHO_SHARD
  model_data: 10101
  slot: 10
  display_name: '&cИмператор'
```

The original chat glyph textures remain the artwork source. Run
`python3 tools/generate_privilege_items.py` to center each gem on a transparent
16×16 item texture and regenerate the legacy overrides, modern item dispatch,
and `previews/privilege-items.png`. The original font glyphs remain unchanged.
Value 10109 restores the default echo shard model beyond this range.

Run `python3 tools/validate_menu.py` and `python3 build.py --no-copy` to validate
and package locally. These checks do not confirm rendering in Minecraft or
implement server click actions. Verify the items in game after installing the pack.
