import network
import time
import ntptime
from machine import Pin
from umqtt.simple import MQTTClient
import secrets
import sys

from machine import Pin, SoftI2C, Timer
from pico_i2c_lcd import I2cLcd
from time import sleep

button = Pin(2, Pin.IN, Pin.PULL_UP)

I2C_ADDR = 0x3f # run i2c scanner script to find correct address
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

i2c = SoftI2C(sda=Pin(0), scl=Pin(1), freq=400000)
lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

partner = "2"

heart_default = [bytearray([0b00000, 0b00000, 0b00000, 0b00001, 0b00011, 0b00010, 0b00010, 0b00010]),
                 bytearray([0b00000, 0b00000, 0b11110, 0b00011, 0b00001, 0b00000, 0b00000, 0b00000]),
                 bytearray([0b00000, 0b00000, 0b01111, 0b11000, 0b10000, 0b00000, 0b00000, 0b00000]),
                 bytearray([0b00000, 0b00000, 0b00000, 0b10000, 0b11000, 0b01000, 0b01000, 0b01000]),
                 bytearray([0b00010, 0b00011, 0b00001, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000]),
                 bytearray([0b00000, 0b00000, 0b10000, 0b11000, 0b01110, 0b00011, 0b00001, 0b00000]),
                 bytearray([0b00000, 0b00000, 0b00001, 0b00011, 0b01110, 0b11000, 0b10000, 0b00000]),
                 bytearray([0b01000, 0b11000, 0b10000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000])]

heart_arrive = [bytearray([0b00000, 0b00000, 0b00000, 0b00001, 0b00011, 0b00010, 0b00010, 0b00010]),
                 bytearray([0b00000, 0b00000, 0b11110, 0b00011, 0b01001, 0b11100, 0b11111, 0b11111]),
                 bytearray([0b00000, 0b00000, 0b01111, 0b11000, 0b10010, 0b00111, 0b11111, 0b11111]),
                 bytearray([0b00000, 0b00000, 0b00000, 0b10000, 0b11000, 0b01000, 0b01000, 0b01000]),
                 bytearray([0b00010, 0b00011, 0b00001, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000]),
                 bytearray([0b01111, 0b00111, 0b10011, 0b11000, 0b01110, 0b00011, 0b00001, 0b00000]),
                 bytearray([0b11110, 0b11100, 0b11001, 0b00011, 0b01110, 0b11000, 0b10000, 0b00000]),
                 bytearray([0b01000, 0b11000, 0b10000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000])]

tim_callback = Timer(-1)
tim_sent = Timer(-1)

    
def msg_callback(topic, msg):
    #print("Topic: {}".format(topic.decode('utf-8')))
    #print("Message: {}".format(msg.decode('utf-8')))
    if msg.decode('utf-8')[:1] == partner:
        draw_arrive()
        lcd.putstr(msg.decode('utf-8')[2:14])
        lcd.move_to(4, 1)
        lcd.putstr(msg.decode('utf-8')[14:22])
        tim_callback.init(mode=Timer.ONE_SHOT, period=6000, callback=draw_default)
    
    
def draw_default(t):
    for i in range(0, 8):
        lcd.custom_char(i, heart_default[i])
    
    #lcd.clear()
    lcd.move_to(0,0)
    lcd.putchar(chr(0))
    lcd.putchar(chr(1))
    lcd.putchar(chr(2))
    lcd.putchar(chr(3))
    lcd.move_to(0,1)
    lcd.putchar(chr(4))
    lcd.putchar(chr(5))
    lcd.putchar(chr(6))
    lcd.putchar(chr(7))
    lcd.move_to(4, 0)
    
def draw_arrive():
    for i in range(0, 8):
        lcd.custom_char(i, heart_arrive[i])
    
    #lcd.clear()
    lcd.move_to(0,0)
    lcd.putchar(chr(0))
    lcd.putchar(chr(1))
    lcd.putchar(chr(2))
    lcd.putchar(chr(3))
    lcd.move_to(0,1)
    lcd.putchar(chr(4))
    lcd.putchar(chr(5))
    lcd.putchar(chr(6))
    lcd.putchar(chr(7))
    lcd.move_to(4, 0)
    
def draw_sent():
    lcd.move_to(14, 1)
    lcd.putchar(chr(223))
    tim_sent.init(mode=Timer.ONE_SHOT, period=4000, callback=draw_default_sent)
    
def draw_default_sent(t):
    lcd.move_to(14, 1)
    lcd.putchar(' ')
    
def double_dig(num):
    if num < 10:
        return "0" + str(num)
    return str(num)

lcd.putstr("Starting up.")

#msg_callback("topic", "1 06/08/26 EST12:34:23")
#draw_sent()

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.WLAN_SSID, secrets.WLAN_PSWD)

timeout = 7
time_elapsed = 0
while wlan.isconnected() == False:
    print('Waiting for connection...')
    lcd.putchar('.')
    time_elapsed += 1
    if time_elapsed > timeout:
        lcd.clear()
        lcd.putstr("Failed to connect to Wi-Fi :(")
        sys.exit()
    sleep(1)

lcd.clear()
lcd.putstr("Connected to Wi-Fi!")  


draw_default(tim_callback)

ntptime.settime()
    

client = MQTTClient("pico1", secrets.AIO_SERVER, port=secrets.AIO_PORT, user=secrets.ADAFRUIT_AIO_USER, password=secrets.ADAFRUIT_AIO_KEY)


client.connect()
print("Connected to MQTT Server")
client.set_callback(msg_callback)
client.subscribe(secrets.AIO_FEED)

lcd.clear()
lcd.putstr("Connected to broker")

while True:
    if button.value() == 0:
        value = time.localtime()
        print("Button pressed!")
        try:
            client.publish(secrets.AIO_FEED, "1 " + double_dig(value[1]) + "/" + double_dig(value[2]) + "/" + double_dig(value[0] - 2000)
                        + " EST" + double_dig(value[3]) + ":" + double_dig(value[4]) + ":" + double_dig(value[5]))
        except OSError as e:
            print("Connection lost, reconnecting...")
            client.connect()
        print(f"Published {value}")
        draw_sent()
        time.sleep(1) 
    try:
        client.check_msg()
    except OSError as e:
        print("Connection lost, reconnecting...")
        client.connect()    
    