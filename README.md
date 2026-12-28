# PvZ2 Gardendless — Русификатор

Русская локализация для **PvZ2 Gardendless 0.16.31** с отдельной утилитой Font Fixer 1.0 для корректного отображения кириллицы.

Переведены интерфейс, растения, зомби, Альманах, диалоги, уровни и другие игровые тексты.

## Скачать

- [PvZ2_Gardendless_Russian_0.16.31.zip](https://raw.githubusercontent.com/KRUTONIK/pvz2-gardendless-russian/main/localization/PvZ2_Gardendless_Russian_0.16.31.zip) — русификатор для тестирования.
- [PvZ2_Gardendless_Font_Fixer_1.0.exe](https://github.com/KRUTONIK/pvz2-gardendless-russian/releases/download/v1.0.0/PvZ2_Gardendless_Font_Fixer_1.0.exe) — исправление отображения кириллицы.

Для версии игры 0.14.0 доступен [релиз v1.0](https://github.com/KRUTONIK/pvz2-gardendless-russian/releases/tag/v1.0.0).

## Установка русификатора

1. Скачайте `PvZ2_Gardendless_Russian_0.16.31.zip`.
2. В игре нажмите `F9`, откройте `Settings → Experimental features` и включите `JS Modding`.
3. В `Mods → Import ZIP` выберите скачанный архив без распаковки. Подтвердите импорт, включите мод, сохраните выбор и примените изменения.
4. Если игра запросит перезапуск, перезапустите её. Выберите **Русский** в настройках языка игры.

## Font Fixer 1.0

1. Полностью закройте Gardendless.
2. Запустите `PvZ2_Gardendless_Font_Fixer_1.0.exe`.
3. Укажите полный путь к `pvzge-0.16.31.exe` или `pvzge-lite.exe`.
4. Настройте шрифт при необходимости и нажмите «Запустить игру».

Настройки сохраняются автоматически. Пока игра открыта, их можно менять кнопкой «Применить».

## Совместимость

- PvZ2 Gardendless 0.16.31, полная версия и Lite
- Windows x64, Tauri

Сборка v1.1 ожидает проверки в игре. [Инструкция для тестировщика](INSTALL-TEST-RU.md)

Исходный код Font Fixer находится в каталоге [`font-fixer`](font-fixer/).
