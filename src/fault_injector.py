"""
Fault Injection Tool for Digital Twin Testing
Injects various faults into the production line simulation
"""
import paho.mqtt.client as mqtt
import json
import time
import random
import argparse
from datetime import datetime
import os


class FaultInjector:
    """Injects faults into the digital twin for testing"""
    
    def __init__(self, mqtt_broker: str = "mqtt-broker", mqtt_port: int = 1883):
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        self.client = mqtt.Client("fault-injector")
        
        self.fault_types = {
            "temperature_spike": "Sudden temperature increase",
            "pressure_drop": "Pressure system failure",
            "mixer_jam": "Mixer motor jam",
            "sensor_drift": "Sensor calibration drift",
            "communication_loss": "Network communication failure",
            "contamination": "Batch contamination event"
        }
    
    def on_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            print(f"Fault Injector connected to MQTT broker")
        else:
            print(f"Failed to connect, return code {rc}")
    
    def connect_mqtt(self):
        """Connect to MQTT broker"""
        self.client.on_connect = self.on_connect
        
        try:
            self.client.connect(self.mqtt_broker, self.mqtt_port, 60)
            self.client.loop_start()
            time.sleep(1)  # Wait for connection
            return True
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
            return False
    
    def inject_temperature_spike(self):
        """Inject temperature spike fault"""
        print("Injecting: Temperature spike (+15°C)")
        fault = {
            "timestamp": datetime.utcnow().isoformat(),
            "fault_type": "temperature_spike",
            "severity": "high",
            "parameters": {"delta_temp": 15.0}
        }
        self.client.publish("nanomed/faults/inject", json.dumps(fault))
    
    def inject_pressure_drop(self):
        """Inject pressure drop fault"""
        print("Injecting: Pressure system failure (-0.5 bar)")
        fault = {
            "timestamp": datetime.utcnow().isoformat(),
            "fault_type": "pressure_drop",
            "severity": "critical",
            "parameters": {"delta_pressure": -0.5}
        }
        self.client.publish("nanomed/faults/inject", json.dumps(fault))
    
    def inject_mixer_jam(self):
        """Inject mixer jam fault"""
        print("Injecting: Mixer motor jam")
        fault = {
            "timestamp": datetime.utcnow().isoformat(),
            "fault_type": "mixer_jam",
            "severity": "critical",
            "parameters": {"speed_reduction": 0.8}
        }
        self.client.publish("nanomed/faults/inject", json.dumps(fault))
    
    def inject_sensor_drift(self):
        """Inject sensor drift fault"""
        print("Injecting: Sensor calibration drift")
        fault = {
            "timestamp": datetime.utcnow().isoformat(),
            "fault_type": "sensor_drift",
            "severity": "medium",
            "parameters": {"drift_rate": 0.1}
        }
        self.client.publish("nanomed/faults/inject", json.dumps(fault))
    
    def inject_random_fault(self):
        """Inject a random fault"""
        fault_methods = [
            self.inject_temperature_spike,
            self.inject_pressure_drop,
            self.inject_mixer_jam,
            self.inject_sensor_drift
        ]
        random.choice(fault_methods)()
    
    def trigger_emergency_stop(self):
        """Trigger emergency stop"""
        print("Triggering: EMERGENCY STOP")
        msg = {"command": "emergency_stop", "timestamp": datetime.utcnow().isoformat()}
        self.client.publish("nanomed/control/emergency_stop", json.dumps(msg))
    
    def list_faults(self):
        """List available fault types"""
        print("\nAvailable Fault Types:")
        print("-" * 50)
        for fault_type, description in self.fault_types.items():
            print(f"  {fault_type}: {description}")
        print()
    
    def interactive_mode(self):
        """Run in interactive mode"""
        print("\n" + "=" * 60)
        print("Fault Injection Tool - Interactive Mode")
        print("=" * 60)
        self.list_faults()
        
        while True:
            print("\nOptions:")
            print("  1. Inject temperature spike")
            print("  2. Inject pressure drop")
            print("  3. Inject mixer jam")
            print("  4. Inject sensor drift")
            print("  5. Inject random fault")
            print("  6. Trigger emergency stop")
            print("  7. List fault types")
            print("  0. Exit")
            
            try:
                choice = input("\nSelect option: ").strip()
                
                if choice == '1':
                    self.inject_temperature_spike()
                elif choice == '2':
                    self.inject_pressure_drop()
                elif choice == '3':
                    self.inject_mixer_jam()
                elif choice == '4':
                    self.inject_sensor_drift()
                elif choice == '5':
                    self.inject_random_fault()
                elif choice == '6':
                    self.trigger_emergency_stop()
                elif choice == '7':
                    self.list_faults()
                elif choice == '0':
                    break
                else:
                    print("Invalid option")
                    
                time.sleep(0.5)
                
            except KeyboardInterrupt:
                break
        
        print("\nExiting fault injector...")
    
    def automated_mode(self, interval: int = 30, duration: int = 300):
        """Run in automated mode with periodic random faults"""
        print(f"\nAutomated fault injection mode")
        print(f"Injecting random faults every {interval} seconds for {duration} seconds")
        
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                self.inject_random_fault()
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nStopping automated mode...")
        
        print("Automated mode complete")


def main():
    parser = argparse.ArgumentParser(description="Fault Injection Tool for Nanomedicine Digital Twin")
    parser.add_argument('--broker', default='localhost', help='MQTT broker address')
    parser.add_argument('--port', type=int, default=1883, help='MQTT broker port')
    parser.add_argument('--mode', choices=['interactive', 'automated'], default='interactive',
                       help='Operation mode')
    parser.add_argument('--interval', type=int, default=30,
                       help='Interval between faults in automated mode (seconds)')
    parser.add_argument('--duration', type=int, default=300,
                       help='Duration of automated mode (seconds)')
    
    args = parser.parse_args()
    
    mqtt_broker = os.getenv("MQTT_BROKER", args.broker)
    mqtt_port = int(os.getenv("MQTT_PORT", args.port))
    
    injector = FaultInjector(mqtt_broker, mqtt_port)
    
    if not injector.connect_mqtt():
        print("Failed to connect to MQTT broker")
        return
    
    try:
        if args.mode == 'interactive':
            injector.interactive_mode()
        else:
            injector.automated_mode(args.interval, args.duration)
    finally:
        injector.client.loop_stop()
        injector.client.disconnect()


if __name__ == "__main__":
    main()
