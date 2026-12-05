# mqtt-fan
MQTT-Enabled Fan Control System for Raspberry Pi

# Closed-Loop MQTT Fan Controller & Telemetry System

MQTT-Enabled Fan Control System for Raspberry Pi. Regulates a 4-wire PWM computer fan's
speed over MQTT and reports real-time RPM telemetry.

## System Architecture
* **Controller (`mqtt_fan.py`):** Runs on the Raspberry Pi connected to the fan hardware. 
    Subscribes to speed commands via MQTT, drives a 25 kHz hardware PWM signal, samples 
    tachometer pulses via `GPIO.add_event_detect` callbacks, and publishes averaged RPM telemetry.
* **Command Center (`command_center.py`):** Runs on a remote host/RPi to publish target 
  speed percentages (`0.0`–`100.0`) and log incoming RPM data.
* **Hardware Isolation:** Uses dual **Onsemi 6N137 optocouplers** to completely 
  isolate the Raspberry Pi's 3.3V GPIO logic from the fan's 12V/5V power domains 
  and ground rails.

## Hardware & Pinout
* **Controller:** Raspberry Pi
* **Actuator:** F14 4-Wire PWM Computer Fan
* **Power:** Triad WSU120-0700-R 12V DC Power Supply + LM340T5 5V Voltage Regulator
* **Isolation & Passives:** 2× Onsemi 6N137 Optocouplers, 100 nF capacitors, resistors (150 Ω, 680 Ω, 1 kΩ, 10 kΩ)
* **Connections:**
  * **PWM Control:** RPi Pin 12 (Hardware PWM @ 25 kHz) → Optocoupler 1 → Fan Control Pin
  * **Tachometer Input:** Fan Sense Pin (Open-Collector, 2 pulses/rev) → 5V Pull-up → Optocoupler 2 → 3.3V 10 kΩ Pull-up → RPi Pin 22

### Schematics
![Altium Schematic](docs/final_schematic.png)

## Prerequisites & Environment
* **OS:** Raspberry Pi OS (developed on a course-provided Linux image)
* **Interfaces Enabled:** Hardware PWM (`/sys/class/pwm/pwmchip0`)
* **Dependencies:** Python 3, `RPi.GPIO`, `paho-mqtt` (`v1.6.1`)

## My Contributions vs. Lab Manual / Starter Code
* **Designed & Implemented:**
  * `mqtt_fan.py` & `fan_controller_monitor.py`: Closed-loop PWM control, threaded callback 
        RPM calculation (averaging 10-sample windows), thread-safe `KeyboardInterrupt` 
        shutdown handling, and JSON-encoded MQTT pub/sub integration.
  * `utilities/pwm_utils.py` (`set_duty_cycle`): Clamped percentage-to-nanosecond duty 
      cycle conversion writing directly to Linux sysfs.
  * **Hardware & Schematics:** Designed the Altium schematics and built the 5V 
      regulator circuit, dual-optocoupler isolation stages, and 10 kΩ pull-up 
      tachometer interface.
* **Provided Starter Code / Lab Guidance:**
  * `command_center.py` (MQTT remote interface) and `utilities/pwm_utils.py` 
        (`__init__` sysfs setup) were provided as coursework starter files.

## Verification & Testing
* Verified 25 kHz PWM duty cycle accuracy on the input to the Control pin on the fan 
        (the output side of Optocoupler 1) using a **Digilent Analog Discovery 2** oscilloscope.
* Validated software RPM calculations against a physical **laser tachometer** across multiple duty cycles.

### Input to Control Pin (25 kHz)
![Input to Control Pin](docs/control_pin_input_pwm.png)

### Output of Tachometer Pin (100% speed)
![Output of Tach Pin](docs/tach_pin_output_pwm.png)

## Build Instructions
Build circuits as specified in Altium schematic. Make sure Hardware PWM is enabled for RPi Pin 12. 
Download paho-mqtt from GitHub on RPi in `mqtt-fan` directory.

* **Single-User** Run `python fan_controller_monitor.py`.
* **Remote Controlled** Run `python mqtt_fan.py <name1> <name2>` 
      on one device and `python command_center.py <name2> <name1>` on the other device.