# Voxi-Alpha

Voxi-Alpha targets the Voxi v13 40 × 60 mm PCB (2542), with ESP32-S3, 16 MB flash and 8 MB octal PSRAM. Build with `pio run -e voxi_alpha` from firmware-c6. The firmware reports the device type as Voxi-Alpha in USB setup and diagnostics.

The 2.7-inch black-and-white display uses J3 and the GDEY027T91 driver. Its SPI pins are GPIO11–14, reset is GPIO15 and BUSY is GPIO16. The board uses an ES8311 audio codec, discrete amplifier enable, separate channel and volume encoders, and a GPIO1 PTT input.

Wi-Fi and ML307R use the existing Voxi configuration flow. The modem starts only when Cellular is selected. This target uses UART1 TX17/RX18 at 115200 baud and GPIO21 for modem power. Verify the installed module baud rate, registration, audio and control directions during bring-up.
