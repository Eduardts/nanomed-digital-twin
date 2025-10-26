"""
OPC-UA to MQTT Bridge
Bridges data between OPC-UA server and MQTT broker
"""
import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime
import os


class OPCUABridge:
    """Bridge between OPC-UA server and MQTT"""
    
    def __init__(self, mqtt_broker: str = "mqtt-broker", mqtt_port: int = 1883):
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        self.client = mqtt.Client("opcua-bridge")
        
        # Simulated OPC-UA variables
        self.opcua_data = {
            "DeviceStatus": "Running",
            "ProductionCount": 0,
            "MaintenanceMode": False,
            "LastMaintenance": "2024-01-01T00:00:00",
            "OperatorID": "OP001",
            "ShiftNumber": 1
        }
    
    def on_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            print(f"OPC-UA Bridge connected to MQTT broker")
        else:
            print(f"Failed to connect, return code {rc}")
    
    def connect_mqtt(self):
        """Connect to MQTT broker"""
        self.client.on_connect = self.on_connect
        
        try:
            self.client.connect(self.mqtt_broker, self.mqtt_port, 60)
            self.client.loop_start()
            return True
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
            return False
    
    def simulate_opcua_data(self):
        """Simulate OPC-UA data changes"""
        self.opcua_data["ProductionCount"] += random.randint(0, 5)
        
        # Occasionally change status
        if random.random() < 0.05:
            statuses = ["Running", "Idle", "Maintenance"]
            self.opcua_data["DeviceStatus"] = random.choice(statuses)
        
        # Shift changes
        hour = datetime.now().hour
        self.opcua_data["ShiftNumber"] = (hour // 8) + 1
    
    def publish_opcua_data(self):
        """Publish OPC-UA data to MQTT"""
        timestamp = datetime.utcnow().isoformat()
        
        for var_name, value in self.opcua_data.items():
            payload = {
                "timestamp": timestamp,
                "variable": var_name,
                "value": value
            }
            self.client.publish(f"nanomed/opcua/{var_name}", json.dumps(payload))
    
    def run(self):
        """Main bridge loop"""
        if not self.connect_mqtt():
            print("Failed to connect to MQTT broker")
            return
        
        print("OPC-UA Bridge started")
        print("Publishing OPC-UA variables to MQTT...")
        
        try:
            while True:
                self.simulate_opcua_data()
                self.publish_opcua_data()
                time.sleep(5)  # 0.2 Hz update rate
                
        except KeyboardInterrupt:
            print("\nShutting down OPC-UA bridge...")
        finally:
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    mqtt_broker = os.getenv("MQTT_BROKER", "mqtt-broker")
    mqtt_port = int(os.getenv("MQTT_PORT", 1883))
    
    bridge = OPCUABridge(mqtt_broker, mqtt_port)
    bridge.run()
