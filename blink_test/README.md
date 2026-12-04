# blink_test — тестовый проект PlatformIO для ESP32-S3 (Arduino Nano ESP32)

Минимальный проект «мигаем светодиодом»: проверка, что тулчейн PlatformIO,
платформа `espressif32` и прошивка Arduino для ESP32-S3 собираются и работают.

## Плата

| Параметр | Значение |
|---|---|
| Board ID | `arduino_nano_esp32` — Arduino Nano ESP32 |
| MCU | ESP32-S3, 240 МГц, 2 ядра |
| Flash / PSRAM | 16 МБ / 8 МБ (в сборке доступно 3 МБ под приложение) |
| Framework | Arduino (espressif32 9.0.0) |
| Порт | native USB-CDC, 115200 бод |

Используемые пины:

- `LED_BUILTIN` = `D13` = **GPIO48** — жёлтый пользовательский светодиод «L»;
- RGB-светодиод платы — отдельные выводы `LED_RED` (GPIO46), `LED_GREEN` (GPIO0),
  `LED_BLUE` (GPIO45), активный уровень **низкий**. В тесте не используется,
  т. к. GPIO0 — это ещё и strap-пин BOOT.

## Что делает прошивка

1. В `setup()` настраивает вывод светодиода, поднимает `Serial` (USB-CDC),
   ждёт хост не дольше 3 с и печатает баннер: частоту CPU, размер Flash и PSRAM.
2. В `loop()` переключает светодиод каждые 500 мс (период 1 Гц) и печатает
   строку-«сердцебиение» с номером мигания и временем работы.

## Сборка

```bash
cd blink_test
pio run                 # собрать
pio run -t clean        # очистить артефакты
pio run -t size         # отчёт о размере
```

Результат сборки (проверено, платформа espressif32 9.0.0):

```
RAM:   17.1% (used 56032 bytes from 327680 bytes)
Flash: 13.4% (used 420783 bytes from 3145728 bytes)
SUCCESS — firmware.bin 427 312 байт
```

Артефакты: `.pio/build/arduino_nano_esp32/firmware.bin`, `firmware.elf`.

## Прошивка и монитор

```bash
pio run -t upload       # залить (bootloader DFU: при необходимости зажать BOOT / дважды RESET)
pio device monitor      # смотреть лог, 115200 бод, декодер исключений ESP32
```

Если плата не определяется по USB или нужен обычный esptool-загрузчик —
раскомментируйте в `platformio.ini`:

```ini
upload_protocol = esptool
upload_speed = 921600
```

## Другая плата ESP32-S3

Если у вас не Arduino Nano ESP32, поменяйте `board` в `platformio.ini`, например:

- `esp32-s3-devkitc-1` — Espressif ESP32-S3-DevKitC-1 (N8);
- `waveshare_esp32_s3_zero` — Waveshare ESP32-S3-Zero (компактная «нано»-плата);
- `um_nanos3` — Unexpected Maker NanoS3.

Полный список: `pio boards esp32-s3`.
