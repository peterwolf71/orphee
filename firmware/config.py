# Câblage de l'Orphée (relevé sur un appareil d'origine, firmware 2023-09-26)

# Écran e-ink DEPG0213BN (contrôleur SSD1680), 128 x 250 px, portrait
EPD_SPI_ID = 1
EPD_SCK = 13
EPD_MOSI = 14
EPD_MISO = 12
EPD_CS = 15
EPD_DC = 27
EPD_RST = 26
EPD_BUSY = 25

# LED RGB (PWM)
LED_R = 17
LED_G = 16
LED_B = 4

# Pas de bouton sur l'Orphée (la broche 19 « BP » de l'ancien firmware n'est pas câblée à un bouton)

# Point d'accès de configuration
AP_PASSWORD = "orphee123"  # 8 caractères minimum (WPA2)

SETTINGS_FILE = "settings.json"
