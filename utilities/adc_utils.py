import spidev

spi = 0

def initialize_adc():
    global spi
    bus = 0
    device = 0

    spi = spidev.SpiDev()
    spi.open(bus, device)
    spi.max_speed_hz = 100000

def read_adc():
    sent = [0x06, 0x00, 0x00]
    received = spi.xfer(sent.copy())

    raw_adc = (received[1] & 0x0F) << 8 | received[2]
    
    return raw_adc

def cleanup():
    print(f"Cleaning up ADC")
    spi.close()