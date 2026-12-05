import time
import sys
import utilities.pwm_utils as pwm_utils
import RPi.GPIO as GPIO

import paho.mqtt.client as mqtt
import json

TACHOMETER_PIN = 22

global in_callback 
global i
global last_time

# this callback runs once when the client connects with the broker
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT broker with result code {rc}")
    print('Subscribing to topic ', sub_topic_name)
    client.subscribe(sub_topic_name)
    
# this callback runs whenever a message is received
def on_message(client, userdata, msg):
    # decode received msg and get desired fan_speed
    data = json.loads(msg.payload.decode())
    fan_speed = data["desired_speed"]
    
    # set PWM duty cycle to control fan speed
    pwm.set_duty_cycle(get_fan_pwm(fan_speed))
    # print a message
    print(f"{sender} requested a fan speed of {fan_speed}")
    
    
# helper funtion that translates a fan speed percentage
# to a PWM duty cycle value
def get_fan_pwm(percent):
    return 100 - percent

# callback function for a tachometer rising edge
def tach_re_callback(channel):
    global in_callback
    global last_time
    global i

    # change status variable to inside the callback func
    in_callback = True
    
    # if first iteration
    if i == 0:
        # set last time to the current time
        last_time = time.time_ns()
    # if 20 iterations have passed, calculate the avg rpm
    elif i % 20 == 0:
        # get current time and calc total time
        curr_time = time.time_ns()
        total_time = curr_time - last_time
        
        # calculate average rpm
        rpm = 60 / ((total_time / 10) / (1000 * 1000000))
        
        # create payload for rpm and publish to topic
        mqtt_fan_payload = {'rpm_publisher_name': my_name, 'fan_rpm_value': rpm}   
        client.publish(pub_topic_name, payload=json.dumps(mqtt_fan_payload), qos=0, retain=False)
        
        # update last_time timestamp
        last_time = curr_time
         
    # incrememnt iteration   
    i += 1
    # change status variable to false before exiting function
    in_callback = False
    
    return
    
# setup GPIO board
GPIO.setmode(GPIO.BOARD)
GPIO.setup(TACHOMETER_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# make object to handle PWM signal generation
pwm = pwm_utils.HW_PWM(25000)
pwm.set_duty_cycle(get_fan_pwm(0.0))

# initialize in_callback status and iteration variable
in_callback = False
i = 0

# get names from cmd line args
my_name = sys.argv[1]
sender = sys.argv[2]

# get publish and subscribe topic names
pub_topic_name = my_name + '/mqtt_fan/fan_rpm_value'
sub_topic_name = sender + '/command_center/desired_speed'

# initialize MQTT server
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("broker.emqx.io", 1883, 60)
client.loop_start()

# add rising edge detection
GPIO.add_event_detect(TACHOMETER_PIN, GPIO.RISING, callback=tach_re_callback)

try:
    # infinite loop
    while True:
        # delay function to allow other processes to run
        time.sleep(1)
        
# when ctrl+c is pressed
except KeyboardInterrupt:
    print('Got Keyboard Interrupt. Cleaning up and exiting')
    
    # wait until out of callback function
    while in_callback:
        time.sleep(0.1)
    
    # turn off fan and exit
    pwm.set_duty_cycle(get_fan_pwm(0.0))
    sys.exit()
        
