"""
PLC Simulator for Nanomedicine Production Line
Simulates various production line sensors and actuators
Publishes data via MQTT
"""
import paho.mqtt.client as mqtt
import json
import time
import random
import math
from datetime import datetime
from typing import Dict, Any
import os


class ProductionLinePLC:
    """Simulates a PLC controlling a nanomedicine production line"""
    
    def __init__(self, mqtt_broker: str = "mqtt-broker", mqtt_port: int = 1883):
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        self.client = mqtt.Client("nanomed-plc")
        self.running = False
        
        # Production line state
        self.state = {
            "reactor_temp": 25.0,  # °C
            "reactor_pressure": 1.0,  # bar
            "mixer_speed": 0.0,  # RPM
            "particle_size": 100.0,  # nm
            "ph_level": 7.0,
            "flow_rate": 0.0,  # mL/min
            "batch_number": 0,
            "production_rate": 0.0,  # units/hour
            "quality_score": 100.0,  # 0-100
            "alarm_active": False,
            "emergency_stop": False
        }
        
        # Process parameters
        self.target_temp = 37.0
        self.target_pressure = 1.2
        self.target_mixer_speed = 500.0
        self.target_particle_size = 50.0
        
        # Production stages
        self.current_stage = "idle"
        self.stage_start_time = time.time()
        
    def on_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            print(f"PLC connected to MQTT broker at {self.mqtt_broker}:{self.mqtt_port}")
            client.subscribe("nanomed/control/#")
        else:
            print(f"Failed to connect, return code {rc}")
    
    def on_message(self, client, userdata, msg):
        """Handle incoming MQTT messages"""
        try:
            payload = json.loads(msg.payload.decode())
            topic = msg.topic
            
            if topic == "nanomed/control/start":
                self.start_production()
            elif topic == "nanomed/control/stop":
                self.stop_production()
            elif topic == "nanomed/control/emergency_stop":
                self.emergency_stop()
            elif topic == "nanomed/control/set_temperature":
                self.target_temp = payload.get("value", self.target_temp)
            elif topic == "nanomed/control/set_pressure":
                self.target_pressure = payload.get("value", self.target_pressure)
                
        except Exception as e:
            print(f"Error processing message: {e}")
    
    def connect_mqtt(self):
        """Connect to MQTT broker"""
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        try:
            self.client.connect(self.mqtt_broker, self.mqtt_port, 60)
            self.client.loop_start()
            return True
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
            return False
    
    def start_production(self):
        """Start production process"""
        if self.current_stage == "idle":
            print("Starting production...")
            self.current_stage = "heating"
            self.stage_start_time = time.time()
            self.state["batch_number"] += 1
            self.state["emergency_stop"] = False
    
    def stop_production(self):
        """Stop production process"""
        print("Stopping production...")
        self.current_stage = "idle"
        self.state["mixer_speed"] = 0.0
        self.state["flow_rate"] = 0.0
    
    def emergency_stop(self):
        """Emergency stop"""
        print("EMERGENCY STOP ACTIVATED!")
        self.state["emergency_stop"] = True
        self.state["alarm_active"] = True
        self.current_stage = "emergency"
        self.state["mixer_speed"] = 0.0
        self.state["flow_rate"] = 0.0
    
    def simulate_heating_stage(self):
        """Simulate reactor heating"""
        # Gradually increase temperature
        temp_diff = self.target_temp - self.state["reactor_temp"]
        self.state["reactor_temp"] += temp_diff * 0.05 + random.uniform(-0.5, 0.5)
        
        # Increase pressure with temperature
        self.state["reactor_pressure"] = 1.0 + (self.state["reactor_temp"] - 25.0) * 0.01
        
        # Check if target reached
        if abs(self.state["reactor_temp"] - self.target_temp) < 1.0:
            self.current_stage = "mixing"
            self.stage_start_time = time.time()
            print("Heating complete, starting mixing...")
    
    def simulate_mixing_stage(self):
        """Simulate mixing process"""
        # Ramp up mixer speed
        if self.state["mixer_speed"] < self.target_mixer_speed:
            self.state["mixer_speed"] += 50 + random.uniform(-5, 5)
        else:
            self.state["mixer_speed"] = self.target_mixer_speed + random.uniform(-20, 20)
        
        # Start flow
        self.state["flow_rate"] = 50.0 + random.uniform(-5, 5)
        
        # Particle size decreases during mixing
        if self.state["particle_size"] > self.target_particle_size:
            self.state["particle_size"] -= 2.0 + random.uniform(-0.5, 0.5)
        
        # pH stabilization
        ph_diff = 7.4 - self.state["ph_level"]
        self.state["ph_level"] += ph_diff * 0.1 + random.uniform(-0.1, 0.1)
        
        # Check if mixing complete (30 seconds)
        if time.time() - self.stage_start_time > 30:
            self.current_stage = "production"
            self.stage_start_time = time.time()
            print("Mixing complete, entering production...")
    
    def simulate_production_stage(self):
        """Simulate steady-state production"""
        # Maintain stable conditions with small variations
        self.state["reactor_temp"] = self.target_temp + random.uniform(-1.0, 1.0)
        self.state["reactor_pressure"] = self.target_pressure + random.uniform(-0.05, 0.05)
        self.state["mixer_speed"] = self.target_mixer_speed + random.uniform(-30, 30)
        self.state["particle_size"] = self.target_particle_size + random.uniform(-5, 5)
        self.state["ph_level"] = 7.4 + random.uniform(-0.2, 0.2)
        self.state["flow_rate"] = 50.0 + random.uniform(-5, 5)
        
        # Calculate production rate
        self.state["production_rate"] = self.state["flow_rate"] * 60  # units/hour
        
        # Quality score based on process parameters
        temp_quality = 100 - abs(self.state["reactor_temp"] - self.target_temp) * 5
        size_quality = 100 - abs(self.state["particle_size"] - self.target_particle_size) * 2
        ph_quality = 100 - abs(self.state["ph_level"] - 7.4) * 20
        
        self.state["quality_score"] = (temp_quality + size_quality + ph_quality) / 3
        
        # Random alarm conditions
        if random.random() < 0.02:  # 2% chance per cycle
            self.state["alarm_active"] = True
            print("Warning: Process parameter deviation detected!")
        else:
            self.state["alarm_active"] = False
    
    def update_state(self):
        """Update PLC state based on current stage"""
        if self.current_stage == "heating":
            self.simulate_heating_stage()
        elif self.current_stage == "mixing":
            self.simulate_mixing_stage()
        elif self.current_stage == "production":
            self.simulate_production_stage()
        elif self.current_stage == "idle":
            # Idle state - gradually cool down
            if self.state["reactor_temp"] > 25.0:
                self.state["reactor_temp"] -= 0.5
            self.state["mixer_speed"] = max(0, self.state["mixer_speed"] - 10)
            self.state["flow_rate"] = 0.0
            self.state["production_rate"] = 0.0
    
    def publish_state(self):
        """Publish current state to MQTT"""
        timestamp = datetime.utcnow().isoformat()
        
        # Publish individual sensor topics
        self.client.publish("nanomed/sensors/temperature", 
                          json.dumps({"value": self.state["reactor_temp"], "timestamp": timestamp}))
        self.client.publish("nanomed/sensors/pressure",
                          json.dumps({"value": self.state["reactor_pressure"], "timestamp": timestamp}))
        self.client.publish("nanomed/sensors/mixer_speed",
                          json.dumps({"value": self.state["mixer_speed"], "timestamp": timestamp}))
        self.client.publish("nanomed/sensors/particle_size",
                          json.dumps({"value": self.state["particle_size"], "timestamp": timestamp}))
        self.client.publish("nanomed/sensors/ph",
                          json.dumps({"value": self.state["ph_level"], "timestamp": timestamp}))
        self.client.publish("nanomed/sensors/flow_rate",
                          json.dumps({"value": self.state["flow_rate"], "timestamp": timestamp}))
        
        # Publish aggregate state
        state_payload = {
            "timestamp": timestamp,
            "stage": self.current_stage,
            "batch_number": self.state["batch_number"],
            "production_rate": self.state["production_rate"],
            "quality_score": self.state["quality_score"],
            "alarm_active": self.state["alarm_active"],
            "emergency_stop": self.state["emergency_stop"],
            "sensors": self.state
        }
        
        self.client.publish("nanomed/plc/state", json.dumps(state_payload))
    
    def run(self):
        """Main simulation loop"""
        if not self.connect_mqtt():
            print("Failed to connect to MQTT broker")
            return
        
        print("PLC Simulator started. Publishing to MQTT...")
        print("Topics:")
        print("  - nanomed/sensors/temperature")
        print("  - nanomed/sensors/pressure")
        print("  - nanomed/sensors/mixer_speed")
        print("  - nanomed/sensors/particle_size")
        print("  - nanomed/sensors/ph")
        print("  - nanomed/sensors/flow_rate")
        print("  - nanomed/plc/state")
        print("\nControl topics:")
        print("  - nanomed/control/start")
        print("  - nanomed/control/stop")
        print("  - nanomed/control/emergency_stop")
        
        self.running = True
        
        try:
            while self.running:
                self.update_state()
                self.publish_state()
                time.sleep(1)  # 1 Hz update rate
                
        except KeyboardInterrupt:
            print("\nShutting down PLC simulator...")
        finally:
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    mqtt_broker = os.getenv("MQTT_BROKER", "mqtt-broker")
    mqtt_port = int(os.getenv("MQTT_PORT", 1883))
    
    plc = ProductionLinePLC(mqtt_broker, mqtt_port)
    plc.run()
