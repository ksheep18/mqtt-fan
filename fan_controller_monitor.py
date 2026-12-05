import time
import sys
import utilities.pwm_utils as pwm_utils
import RPi.GPIO as GPIO

TACHOMETER_PIN = 22
OUT_FILE = "rpm_value_file.txt"

global in_callback 
global i
global last_time

def get_fan_pwm(percent):
    return 100 - percent

def rising_edge_callback(channel):
    global in_callback
    global last_time
    global i

    in_callback = True
    
    if i == 0:
        last_time = time.time_ns()
    elif i % 20 == 0:
        curr_time = time.time_ns()
        total_time = curr_time - last_time
        
        rpm = 60 / ((total_time / 10) / (1000 * 1000000))
            
        with open(OUT_FILE, "a") as f:
            f.write(str(rpm) + "\n")
            
        last_time = curr_time
            
    i += 1
    in_callback = False
    
    return
    
def main():
    GPIO.setmode(GPIO.BOARD)
    
    GPIO.setup(TACHOMETER_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    pwm = pwm_utils.HW_PWM(25000)
    pwm.set_duty_cycle(100.0)

    global in_callback
    in_callback = False

    global i
    i = 0

    GPIO.add_event_detect(TACHOMETER_PIN, GPIO.RISING, callback=rising_edge_callback)

    try:
        while True:
            pwm_value = float(input("Enter desired fan speed percentage (0.0 to 100.0): "))
            pwm.set_duty_cycle(get_fan_pwm(pwm_value))
            if pwm_value < 0.0:
                print('ERROR: Duty cycle below 0.0')
            if pwm_value > 100.0:
                print('ERROR: Duty cycle above 100.0')
            
    except KeyboardInterrupt:
        print('Got Keyboard Interrupt. Cleaning up and exiting')
        
        while in_callback:
            time.sleep(0.1)
        
        pwm.set_duty_cycle(100.0)
        sys.exit()
        
    
if __name__ == "__main__":
    main()
