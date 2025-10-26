# Nanomedicine Digital Twin

A complete Industry 4.0 digital twin of a nanomedicine pilot production line using MQTT, OPC-UA, InfluxDB, and Grafana for real-time monitoring and fault injection testing.

## Overview

This project simulates a pharmaceutical nanomedicine production line with:
- **MQTT-based virtual PLCs** simulating production sensors and actuators
- **OPC-UA bridge** for industrial protocol integration
- **InfluxDB** for time-series data storage
- **Grafana dashboards** for real-time visualization
- **Fault injection** capabilities for testing resilience

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│ PLC         │─────▶│ MQTT Broker  │◀─────│ OPC-UA      │
│ Simulator   │      │ (Mosquitto)  │      │ Bridge      │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ├──────────┐
                            ▼          ▼
                     ┌─────────────┐  ┌──────────────┐
                     │ InfluxDB    │  │ Grafana      │
                     │ (Time-series│  │ (Dashboard)  │
                     └─────────────┘  └──────────────┘
                            ▲
                            │
                     ┌─────────────┐
                     │ Fault       │
                     │ Injector    │
                     └─────────────┘
```

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+

### Running the Digital Twin

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access Grafana
# Open browser: http://localhost:3000
# Login: admin / admin

# Access InfluxDB
# Open browser: http://localhost:8086
```

### Fault Injection

```bash
# Interactive mode
python src/fault_injector.py --broker localhost --mode interactive

# Automated mode (inject faults every 30 seconds for 5 minutes)
python src/fault_injector.py --broker localhost --mode automated --interval 30 --duration 300
```

## Services

### MQTT Broker (Mosquitto)
- **Port**: 1883 (MQTT), 9001 (WebSocket)
- **Purpose**: Central message bus for all IoT communications

### Grafana
- **Port**: 3000
- **Credentials**: admin / admin
- **Purpose**: Real-time dashboard visualization

### InfluxDB
- **Port**: 8086
- **Credentials**: admin / adminpass
- **Org**: nanomed
- **Bucket**: production
- **Purpose**: Time-series data storage

### PLC Simulator
- **Purpose**: Simulates production line sensors
- **Topics**: `nanomed/sensors/*`, `nanomed/plc/state`
- **Sensors**: temperature, pressure, mixer_speed, particle_size, pH, flow_rate

### OPC-UA Bridge
- **Purpose**: Bridges OPC-UA variables to MQTT
- **Topics**: `nanomed/opcua/*`

### Fault Injector
- **Purpose**: Test system resilience
- **Faults**: temperature spike, pressure drop, mixer jam, sensor drift

## MQTT Topics

### Sensor Data
- `nanomed/sensors/temperature` - Reactor temperature (°C)
- `nanomed/sensors/pressure` - Reactor pressure (bar)
- `nanomed/sensors/mixer_speed` - Mixer RPM
- `nanomed/sensors/particle_size` - Particle size (nm)
- `nanomed/sensors/ph` - pH level
- `nanomed/sensors/flow_rate` - Flow rate (mL/min)

### Control
- `nanomed/control/start` - Start production
- `nanomed/control/stop` - Stop production
- `nanomed/control/emergency_stop` - Emergency stop

### State
- `nanomed/plc/state` - Aggregate PLC state
- `nanomed/opcua/*` - OPC-UA variables

### Faults
- `nanomed/faults/inject` - Inject faults

## Production Stages

1. **Idle** - System at rest
2. **Heating** - Reactor heating to target temperature (37°C)
3. **Mixing** - High-speed mixing for particle size reduction
4. **Production** - Steady-state manufacturing

## Monitoring Metrics

- Production rate (units/hour)
- Quality score (0-100)
- Batch number
- Alarm status
- Process parameters (temp, pressure, pH, etc.)

## Why Industry 4.0 for Pharma?

- **Real-time monitoring**: Continuous quality assurance
- **Predictive maintenance**: Fault detection before failures
- **Data-driven optimization**: Process parameter tuning
- **Regulatory compliance**: Complete audit trails
- **Remote operation**: Pandemic-proof manufacturing

## Development

### Add Custom Sensors

Edit `src/plc_simulator.py` and add to `self.state` dict:

```python
self.state["new_sensor"] = 0.0
```

### Create Grafana Dashboards

1. Access Grafana at http://localhost:3000
2. Add InfluxDB as data source
3. Create new dashboard with queries:
   ```flux
   from(bucket: "production")
     |> range(start: -1h)
     |> filter(fn: (r) => r["_measurement"] == "sensors")
     |> filter(fn: (r) => r["_field"] == "temperature")
   ```

### Custom Fault Types

Add to `src/fault_injector.py`:

```python
def inject_custom_fault(self):
    fault = {
        "timestamp": datetime.utcnow().isoformat(),
        "fault_type": "custom_fault",
        "severity": "high",
        "parameters": {"param": value}
    }
    self.client.publish("nanomed/faults/inject", json.dumps(fault))
```

## Troubleshooting

### Services not starting
```bash
docker-compose down -v
docker-compose up -d --build
```

### MQTT connection issues
```bash
# Test MQTT broker
mosquitto_sub -h localhost -t "nanomed/#" -v
```

### InfluxDB not receiving data
```bash
# Check bridge logs
docker-compose logs mqtt-influx-bridge
```

## License

MIT License

## References

- Industry 4.0 in Pharmaceutical Manufacturing
- Digital Twin Technology for Process Optimization
- MQTT Protocol for Industrial IoT
- OPC-UA for Industrial Automation
