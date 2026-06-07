import network
import time
from machine import Pin
from umqtt.simple import MQTTClient
import secrets

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.WLAN_SSID, secrets.WLAN_PSWD)

time.sleep(5)
print(wlan.isconnected())

client = MQTTClient("client_id", secrets.AIO_SERVER, port=secrets.AIO_PORT, user=secrets.ADAFRUIT_AIO_USER, password=secrets.ADAFRUIT_AIO_KEY)

try:
    client.connect()
    print("Connected to Adafruit IO!")
    
    # Example: Publishing a value
    value = "test"
    client.publish(secrets.AIO_FEED, value)
    print(f"Published {value} to {secrets.AIO_FEED}")
    
finally:
    client.disconnect()