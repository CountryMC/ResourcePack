# Links menu

The new page does not alter the existing menu artwork. Its patterned panel with a title plaque and no hero artwork contains a recessed, stepped icon zone. The menu has five rows (45 slots). Slot indexing is zero-based.
The website is provisionally in slot 13; TikTok, YouTube, Discord, Telegram and
VK occupy slots 20–24. Rules, Wiki and Map occupy slots 30–32. YouTube uses the supplied
https://www.youtube.com/@countrymc_ destination.

## Installation

1. Install `dist/test.zip` as the server resource pack and refresh client packs.
2. Copy `examples/links.yml` to the DeluxeMenus `gui_menus` directory.
3. Add this entry under the existing `gui_menus` mapping in DeluxeMenus config:

```yaml
links:
  file: links.yml
```

4. Reload DeluxeMenus and open `/links`.

The title is `&f\uE724\uE72A` (the YAML contains the actual characters). The
menu bitmap uses the existing 176×208 / height 208 / ascent 89 metrics. Nine
additional 16×16 bitmap providers, U+E730–U+E738, render the same icons in chat
and item tooltips at height 9, ascent 8. Both font registrations include them.
The transparent ECHO_SHARD item retains CustomModelData 10004.

Slot 8 returns to the existing `main` menu with CustomModelData 10002.

Both left and right clicks on links close the menu and send a private clickable JSON
message with the chosen icon, name and URL. DeluxeMenus provides the server click handling; the pack alone
cannot register `/links` or send chat messages.

Source: https://wiki.helpch.at/helpchat-plugins/deluxemenus/options-and-configurations/actions

## Regeneration and checks

Edit `design/links-layout.json` and run `python3 tools/generate_main_menu.py`,
`python3 tools/validate_menu.py`, and `python3 build.py`. The attached atlas is
preserved in `design/links-icons/source.png`; crops are generated from recorded
origins. `previews/links_menu.png` is an enlarged bitmap preview, not an in-game
screenshot. Verify title alignment, tooltip glyphs, click routing and URL opening
in game against the deployed Minecraft/DeluxeMenus version.

## Local deployment

Installed as `links.yml` in `/home/azzztec/Desktop/mine-servers/21.11/plugins/DeluxeMenus/gui_menus` and registered in the sibling `config.yml`. Configuration reload and an in-game check remain required.

The plaque is copied directly from the shared frame. The recessed zone follows
the nine 18×18 slot cells. Social and website icons are cropped from the supplied atlas and scaled with
nearest neighbor. Social icons have their outer pixel trimmed and saturation
raised by 85%. See `previews/links_click_regions.png`.
