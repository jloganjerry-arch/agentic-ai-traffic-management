# 🚦 Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management
### *Autonomous Next-Gen Smart City Traffic Signal Control & Cyber-Command 2.0*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite-61DAFB.svg?logo=react)](https://react.dev)
[![TailwindCSS](https://img.shields.io/badge/Styling-TailwindCSS%203.4-38B2AC.svg?logo=tailwind-css)](https://tailwindcss.com)
[![SUMO](https://img.shields.io/badge/Simulation-Eclipse%20SUMO%20%2F%20TraCI-00599C.svg)](https://eclipse.dev/sumo/)
[![MQTT](https://img.shields.io/badge/Protocol-MQTT%20%2F%20ESP32-660066.svg)](https://mqtt.org)

> An intelligent, adaptive traffic management system that combines **Agentic AI, Multi-Agent Systems, SUMO traffic simulation, real-time TraCI telemetry, dynamic signal optimization, WebSockets, MQTT, and ESP32-based hardware control**.

---

## 📌 Overview

Urban traffic congestion is a major challenge caused by increasing vehicle density, unpredictable traffic patterns, long waiting times, and inefficient fixed-time traffic signal systems. Traditional traffic signals operate using predefined timings and are unable to dynamically respond to changing traffic conditions.

This project implements an **Agentic AI-Driven Multi-Agent System for Intelligent Traffic Management** that continuously monitors traffic conditions, analyzes congestion patterns, generates adaptive signal timing decisions, validates safety constraints, and communicates the resulting signal commands to an ESP32-based hardware prototype.

The system bridges:
**Traffic Simulation → AI Decision Making → Real-Time Dashboard → IoT Communication → Physical Traffic Signal Prototype**

---

## 🎯 Key Capabilities

- **Real-Time Simulation Telemetry**: Continuously extracts vehicle counts, speeds, queue lengths, and densities via **TraCI** from **Eclipse SUMO**.
- **Collaborative 5-Agent Pipeline**: Decentralized intelligent agents for Monitoring, Analysis, Optimization, Supervisory policy, and Safety clearance gating.
- **Emergency Green Wave Preemption**: 1-Click fast-access override for first responders (Ambulance, Fire Truck, Police) locking green wave corridors.
- **Predictive Horizon Forecasting**: AI forecasts congestion and bottleneck risks at **+15 min**, **+30 min**, and **+60 min** horizons.
- **IoT Hardware Integration**: Bidirectional MQTT communication (`traffic/signals/state`, `traffic/hardware/telemetry`) with physical ESP32 microcontrollers.
- **Cyber-Command 2.0 Web Dashboard**: Immersive operations interface built with React, Vite, Framer Motion, and Tailwind CSS.

---

## 🧠 Multi-Agent AI Architecture

```mermaid
graph TD
    SUMO["Eclipse SUMO / TraCI Simulation"] -->|Real-Time Telemetry| Ingestion["Data Ingestion Layer"]
    Camera["Computer Vision Feeds"] -->|Vehicle Counts| Ingestion
    
    subgraph "Autonomous 5-Agent Pipeline"
        Ingestion --> Mon["1. Traffic Monitoring Agent"]
        Mon --> Ana["2. Traffic Analysis Agent"]
        Ana --> Opt["3. Signal Optimization Agent"]
        Opt --> Sup["4. Supervisor Agent"]
        Sup --> Safe["5. Traffic Safety Agent"]
    end
    
    Safe -->|Verified Phase Decisions| Controller["Signal Controller & State Machine"]
    Controller -->|TraCI Phase Updates| SUMO
    Controller -->|MQTT Topics| MQTT["MQTT Broker (Mosquitto)"]
    MQTT -->|GPIO Hardware Driving| ESP32["Physical ESP32 Traffic Lights"]
    
    Controller -->|WebSocket Stream| Web["React Dashboard (Cyber-Command 2.0)"]
```

### Agent Roles:
1. **Traffic Monitoring Agent**: Real-time vehicle detection, queue lengths, speeds from TraCI/SUMO and vision sensors.
2. **Traffic Analysis Agent**: Computes approach densities, congestion risk index, and Highway Capacity Manual Level of Service (LOS A–F).
3. **Signal Optimization Agent**: GLIDE dynamic split allocation, platoon extension, and gap-out thresholds.
4. **Supervisor Agent**: Multi-corridor policy arbitration, fairness enforcement, and starvation prevention.
5. **Traffic Safety Agent**: Physical safety gatekeeper ensuring mutual exclusion, yellow clearance (3.0s), all-red clearance (2.0s), and dilemma-zone verification.

---

## 📁 Repository Structure

```
.
├── config/                    # SUMO network configuration & XMLs
├── dataset/                   # Historical and generated traffic datasets
├── networks/                  # SUMO intersection net definitions
├── routes/                    # SUMO traffic demand routes & trips
├── traffic-control-center/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── agents/        # 5-Agent pipeline implementations
│   │   │   ├── api/           # FastAPI REST & WebSocket endpoints
│   │   │   ├── core/          # Pipeline executor, signal controller, config
│   │   │   ├── data_providers/# TraCI/SUMO, Camera, and Synthetic providers
│   │   │   ├── models/        # Pydantic schemas and domain models
│   │   │   ├── mqtt/          # MQTT client & ESP32 telemetry bridge
│   │   │   ├── tests/         # Automated pytest suite
│   │   │   └── websocket/     # High-speed WebSocket streaming feeds
│   │   └── requirements.txt
│   ├── firmware/              # ESP32 Arduino/C++ MQTT firmware
│   └── frontend/              # Cyber-Command 2.0 React 18 + Vite dashboard
├── LICENSE
└── README.md
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**
- *(Optional)* **Eclipse SUMO 1.18+**

### 1. Backend Setup
```bash
cd traffic-control-center/backend
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be available at `http://localhost:8000/docs`.

### 2. Frontend Setup
```bash
cd traffic-control-center/frontend
npm install
npm run dev
```
Open your browser at `http://localhost:3000` to view the Cyber-Command dashboard.

### 3. Run Automated Tests
```bash
cd traffic-control-center/backend
python -m unittest discover -s app/tests -v
```

---

## 🔒 Five-Agent Safety Gate & Verification Boundaries

Detailed architecture documentation is maintained in [FIVE_AGENT_SAFETY_ARCHITECTURE.md](file:///C:/Traffic%20Project/traffic-control-center/FIVE_AGENT_SAFETY_ARCHITECTURE.md).

The live `DataFlowPipeline` runs **Stage 5 (`TrafficSafetyAgent`)** under a two-stage rollout (`SAFETY_ENFORCEMENT_MODE`: Stage A `shadow` -> Stage B `enforced` hard gate):
- **Architectural Separation**: `TrafficSafetyAgent` never imports MQTT clients, TraCI actuation, or ESP32 GPIO libraries; it returns `SafetyVerdict` tokens gated by `DataFlowPipeline` and `SumoTrafficProvider`.
- **Conflict-Box & Stopping Clearance**: Converts speed cleanly (`km/h -> m/s`), uses measured SUMO stop-line distances (`lane_len - lane_position_m`), inspects opposing vehicular internal corridors discovered dynamically via `getControlledLinks`, and enforces mandatory `Yellow (3.0 s) -> All-Red (2.0 s) -> Target Green`. *(Prototype stopping assumptions: `t_r = 1.0 s`, `a = 3.5 m/s^2`; does not claim field safety certification.)*
- **Fail-Safe & Controller Recovery**: Missing or uncalibrated `camera_yolo` standby telemetry explicitly returns `NOT_VERIFIABLE` (`is_safe = False`, never `SAFE_TO_EXECUTE`), while bounded consecutive dilemma holds (`max = 3`) and Supervisor `max_green = 60 s` prevent infinite phase freezing.
- **Verified vs. Pending Hardware Status**: `87/87` backend `unittest` cases and Vite production build pass cleanly; **physical ESP32 GPIO wiring, live hardware LED actuation, hardware ACKs, and field camera spatial calibration remain Pending Validation**.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
