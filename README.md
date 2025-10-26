# Digital Twin of Nanomedicine Pilot Line

A digital twin simulation of a nanomedicine production line using MQTT, OPC-UA, and Grafana for monitoring.

## Project Structure

```
nanomed-digital-twin/
├── docker-compose.yml         # Docker Compose for MQTT broker, Grafana, OPC-UA simulator
├── src/
│   ├── plc_simulator.py       # Python script simulating PLC behavior (MQTT publisher)
│   ├── opcua_bridge.py        # Python script for OPC-UA to MQTT bridging
│   └── fault_injector.py      # Script to inject faults into the twin
├── grafana/
│   └── dashboards/            # Grafana dashboard definitions
├── README.md
└── requirements.txt           # Python dependencies (paho-mqtt, opcua)
```

## Overview

Digital twin of a nanomedicine manufacturing line with real-time monitoring, fault injection, and industrial IoT protocols.

## License

MIT License
