
import network
import time
import socket 
import machine
import dht 
from umqtt.simple import MQTTClient

sensor = dht.DHT22(machine.Pin(21))

led = machine.Pin("LED", machine.Pin.OUT)

SSID = 'Sofia'
PASSWORD = 'Tjorven123'

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Connecting to Wi-Fi...")
while not wlan.isconnected():
    time.sleep(1)

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]
print("IP Address:", ip)

BROKER = "iot.research.hamk.fi"
client = MQTTClient("pico_w_2606460", BROKER, port=1883, keepalive=60)
client.connect()

temperature_topic = b"HAMK/Fo/DTH22/2606460/temperature"
humidity_topic = b"HAMK/Fo/DTH22/2606460/humidity"

# Create HTTP server
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP server is running...")

# HTML page to be displayed in the browser
while True:
    conn,addr = server.accept()

    request = conn.recv(1024).decode()

    if "GET /send" in request:
        sensor.measure()
        temperature = sensor.temperature()
        humidity = sensor.humidity()

        client.publish(temperature_topic, str(temperature))
        client.publish(humidity_topic, str(humidity))

        led.on()
        time.sleep(1)
        led.off()

    html = """
<html>
  <body>
    <h1>Pico W</h1>
    <p>IP address: """ + ip + """</p>
    <p>
    <a href="/send"><button>Send DHT22 data</button></a>
    </p>
  </body>
</html>
"""

    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    conn.close()
