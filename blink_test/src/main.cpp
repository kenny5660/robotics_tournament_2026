/*
 * Blink test for the Arduino Nano ESP32 (ESP32-S3) built with PlatformIO.
 *
 * Onboard hardware used:
 *   - User LED "L" (yellow): D13 = GPIO48, exposed as LED_BUILTIN.
 *   - RGB LED: separate pins LED_RED (GPIO46), LED_GREEN (GPIO0),
 *     LED_BLUE (GPIO45), active LOW. Not driven here on purpose: GPIO0 is
 *     also the BOOT strap pin.
 *   - Native USB-CDC serial port at 115200 baud (ARDUINO_USB_CDC_ON_BOOT=1).
 *
 * Expected behaviour: the yellow LED toggles every 500 ms and a heartbeat
 * line is printed to the serial monitor.
 */

#include <Arduino.h>

static constexpr uint8_t  kLedPin  = LED_BUILTIN;  // D13 -> GPIO48
static constexpr uint32_t kBlinkMs = 500;

static uint32_t g_blinks = 0;

void setup() {
    pinMode(kLedPin, OUTPUT);
    digitalWrite(kLedPin, LOW);

    Serial.begin(115200);
    // Do not block forever if no host is attached to the USB-CDC port.
    const uint32_t wait_start = millis();
    while (!Serial && (millis() - wait_start) < 3000) {
        delay(10);
    }

    Serial.println();
    Serial.println("=========================================");
    Serial.println("  PlatformIO blink test");
    Serial.println("  Board: Arduino Nano ESP32 (ESP32-S3)");
    Serial.printf("  CPU:   %lu MHz\n", (unsigned long)getCpuFrequencyMhz());
    Serial.printf("  Flash: %lu bytes\n", (unsigned long)ESP.getFlashChipSize());
    Serial.printf("  PSRAM: %lu bytes\n", (unsigned long)ESP.getPsramSize());
    Serial.printf("  LED:   GPIO%u, period %lu ms\n",
                  (unsigned)kLedPin, (unsigned long)(2 * kBlinkMs));
    Serial.println("=========================================");
}

void loop() {
    digitalWrite(kLedPin, HIGH);
    Serial.printf("[%8lu ms] blink #%lu -> LED ON\n",
                  (unsigned long)millis(), (unsigned long)++g_blinks);
    delay(kBlinkMs);

    digitalWrite(kLedPin, LOW);
    Serial.printf("[%8lu ms] blink #%lu -> LED OFF\n",
                  (unsigned long)millis(), (unsigned long)g_blinks);
    delay(kBlinkMs);
}
