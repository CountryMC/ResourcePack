# Сборка ресурспака

## Minecraft 26.3 and 26.4

The Telegram pack update adds 51 `veloria` item definitions, their 51 models,
and two textures. Existing menu assets and integration IDs are preserved.

Build the combined pack or standalone release archives without installing them:

```sh
python3 tools/generate_compatibility.py
python3 tools/validate_menu.py
python3 tools/validate_compatibility.py
python3 build.py --no-copy
python3 build.py --target 26.3 --no-copy
python3 build.py --target 26.4 --no-copy
```

Outputs are `dist/test.zip`, `dist/resource-pack-26.3.zip`, and
`dist/resource-pack-26.4.zip`. The standalone archives flatten the applicable
overlays in manifest order and declare only their target release format.
Omitting `--no-copy` also copies the resulting ZIP into the local Minecraft
`resourcepacks` directory.

The release resource formats are **97.1** for
[26.3](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3)
and **104.0** for
[26.4](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4).
The combined manifest retains the existing legacy format range and caps support
at 104.0. Its new ModelEngine overlays use release-specific shader interfaces,
explicit varying locations, ShaderC includes, and each release's OIT/fog path.
See [compatibility source notes](design/compatibility/README.md).

Archive validation and shader compilation do not establish in-game rendering
compatibility. Verify menus and animated ModelEngine entities in both target
clients, including OpenGL/Vulkan and Improved Transparency settings, before
deploying the pack to a server.

Требуется Python 3, дополнительные зависимости не нужны.

```sh
python3 build.py
```

Готовый архив: `dist/test.zip`. Его можно скопировать в каталог
`resourcepacks` Minecraft или разместить на сервере для скачивания игроками.
Повторный запуск перезаписывает архив.

В ZIP включаются `pack.mcmeta` в корне, `pack.png`, `assets`, все каталоги
overlays из `pack.mcmeta` и `readme.yml` с указанием авторства. Скрипт и служебные
файлы репозитория в архив не попадают. Скрипт можно запускать из любого каталога.

## Главное меню — «Основное»

Графика использует существующие шапку, плашку и фон `menu_6.png`.
Готовый вид: [previews/main_menu.png](previews/main_menu.png).
Карточки имеют пиксельное скругление, вкладки — светлое выпуклое и тёмное
нажатое состояния. На странице «Основное» нажата средняя вкладка.

Меню рассчитано на **54 слота (6 строк)**. Номера слотов отсчитываются от 0.
Схема для серверного обработчика: `examples/main_menu.json`.
Заголовок для обычного шрифта Minecraft: `&f`
(если плагин поддерживает `&f`; для JSON-компонента задайте `color: "white"`).
Те же символы доступны в отдельном шрифте `politmenu:main_menu`.
Не добавляйте к заголовку пробелы, жирность или курсив: они меняют совмещение.

- Магазин: блок слева сверху, 3×2, кликабельный якорь 1.
- Донат: 3×3 от слота 3.
- Халява: 3×2 от слота 6.
- Медиа: 3×2 от слота 18; Telegram, VK, YouTube, TikTok, Discord.
- Профиль: 3×2 от слота 24.
- Телепорт: 3×1 от слота 30.
- Нижняя строка: «Денюжки» 45–47, «Основное» 48–50, «Механики» 51–53.

Слот 1 магазина трактуется как якорь внутри левого блока (0–2 и 9–11),
чтобы магазин не пересекался с донатом. Все области перечислены в `slots`
схемы. Рекомендуется обрабатывать клик по каждому слоту области, отменять
перетаскивание и перенос предметов, оставлять строку 36–44 пустой.
Для областей кликов используйте `ECHO_SHARD` с `CustomModelData: 10004` —
это прозрачная модель. На новых версиях с компонентом custom_model_data
значение задаётся как первый элемент `floats`. Не показывайте имя предмета,
если серверный API поддерживает скрытие подсказки; иначе задайте название кнопки.

Серверного обработчика в этом репозитории нет: ресурс-пак задаёт внешний вид,
а открытие меню, команды кнопок, отмену переноса и выбор вкладки подключает
плагин сервера. Для переключения состояния заменяйте последний символ заголовка:
`` — «Денюжки», `` — «Основное», `` — «Механики».
Эти символы меняют только нижнюю навигацию. Содержимое двух других страниц
пока не реализовано, поэтому обработчик не должен открывать их как готовые
разделы. Отдельные PNG обоих состояний каждой вкладки лежат в
`assets/politmenu/textures/gui/tab_*`.

Повторная генерация графики и схемы: `python3 tools/generate_main_menu.py`
(нужен Pillow). Обычная сборка `python3 build.py` зависимостей не требует.
Скрипт сборки сейчас сохраняет результат в `dist/test.zip`.

### Обновлённое оформление

Надписи используют узкий угловатый пиксельный шрифт высотой 6 пикселей
по референсам; основные буквы имеют ширину 4 пикселя. Начертание всех надписей
белое (`#FFFFFF`), с тёмной тенью строго на 1 пиксель вниз;
под надписями — однотонная тёмная полоса. У активной вкладки текст затемнён
до `#B87B49`; остальные вкладки сохраняют белый текст.
Буква «Д» имеет трапециевидный корпус, нижнюю перекладину и две ножки.
Иконки заменены на пиксельные рисунки с тёмным контуром и светлой обводкой
по первым двум референсам. Текстуры глифов имеют размер 176×208,
в пределах лимита Minecraft 256×256 на один глиф. Рисование выполняется
в двойном разрешении, затем результат сохраняется в совместимом размере.
Координаты слотов, символы заголовка и `CustomModelData` не изменились.
Сборка проверяет размеры глифов и останавливается при превышении лимита.

Исходный атлас иконок: `design/main-menu-icons.png` (встроенный imagegen).
Значки соцсетей без обводки: `design/media-icons.png`.
Промпты: `design/prompts.md`. Генератор использует сохранённые атласы и не
требует повторного вызова imagegen.

Иконки кнопок возвращены к прежним размерам и расположению у краёв;
медиа-значки размещены прежней группой. Иконка телепорта
сохранена в прежнем размере и положении. Узор карточек чередуется:
прерывистая парная штриховка — магазин и профиль; шевроны — донат и медиа;
ромбовая сетка — халява и телепорт (на узкой карточке видна только малая часть).
