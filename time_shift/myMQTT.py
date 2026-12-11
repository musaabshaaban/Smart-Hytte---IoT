import paho.mqtt.client as PahoMQTT

#Basic MQTT utility class
class MyMQTT:
    def __init__(self, clientID, broker, port, notifier):
        self.broker = broker
        self.port = port
        self.notifier = notifier
        self._paho_mqtt = PahoMQTT.Client(PahoMQTT.CallbackAPIVersion.VERSION2, clientID, False)
        self._paho_mqtt.on_connect = self.myOnConnect
        self._paho_mqtt.on_message = self.myOnMessageReceived

    def myOnConnect(self, client, userdata, flags, reason_code, properties=None):
        print(f"Connected to {self.broker} with result code: {reason_code}")

    def myOnMessageReceived(self, paho_mqtt, userdata, msg):
        self.notifier.notify(msg.topic, msg.payload)

    def myPublish(self, topic, msg):
        self._paho_mqtt.publish(topic, msg, 2)

    def mySubscribe(self, topic):
        self._paho_mqtt.subscribe(topic, 2)
        
    def start(self):
        self._paho_mqtt.connect(self.broker, self.port)
        self._paho_mqtt.loop_start()
        
    def stop(self):
        self._paho_mqtt.loop_stop()
        self._paho_mqtt.disconnect()