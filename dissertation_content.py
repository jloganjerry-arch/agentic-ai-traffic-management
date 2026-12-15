"""
Comprehensive Academic Content for PSG Polytechnic College Dissertation
Diploma in Computer Networking

PROJECT TITLE: AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT
"""

STUDENTS = [
    {"name": "JEEVAHARAN K", "roll": "24DC17"},
    {"name": "MANIKANDAN D", "roll": "24DC27"},
    {"name": "YOGESHWARAN P", "roll": "24DC52"},
    {"name": "KRISHNAA SUBRAMANI", "roll": "25CH08"},
    {"name": "LOGAN JERRY J", "roll": "25CH09"}
]

GUIDE = {
    "name": "Ms. P. ABIRAMI",
    "designation": "Lecturer",
    "department": "Department of Computer Networking"
}

HOD = {
    "name": "Mrs. S. BRINDHA",
    "designation": "Head of the Department",
    "department": "Department of Computer Networking"
}

PRINCIPAL = {
    "name": "Dr. B. GIRIRAJ",
    "designation": "Principal",
    "institution": "PSG Polytechnic College"
}

COLLEGE_INFO = {
    "institution": "PSG POLYTECHNIC COLLEGE",
    "autonomous": "(Autonomous and an ISO 9001:2015 certified Institution)",
    "location": "COIMBATORE – 641 004",
    "department": "DEPARTMENT OF COMPUTER NETWORKING",
    "degree": "DIPLOMA IN COMPUTER NETWORKING",
    "academic_year": "2025–2026",
    "month_year": "APRIL / MAY 2026"
}

PROJECT_TITLE = "AGENTIC AI-DRIVEN MULTI-AGENT SYSTEM FOR INTELLIGENT TRAFFIC MANAGEMENT"
PROJECT_SUBTITLE = "Autonomous Next-Gen Smart City Traffic Signal Control & Cyber-Command 2.0"

# -------------------------------------------------------------------------
# TABLE OF CONTENTS STRUCTURE (Only Chapter and Section Headings - Rule 5)
# -------------------------------------------------------------------------
TOC_ITEMS = [
    ("BONAFIDE CERTIFICATE", 3),
    ("ACKNOWLEDGEMENTS", 4),
    ("SYNOPSIS", 5),
    ("LIST OF TABLES", 8),
    ("LIST OF FIGURES", 8),
    ("CHAPTER 1: INTRODUCTION", 9),
    ("  1.1 BACKGROUND AND MOTIVATION", 9),
    ("  1.2 URBAN CONGESTION CHALLENGES & LEGACY TRAFFIC CONTROL SYSTEMS", 10),
    ("  1.3 EMERGENCE OF AGENTIC AI AND MULTI-AGENT SYSTEMS", 11),
    ("  1.4 ROLE OF COMPUTER NETWORKING AND IOT IN INTELLIGENT TRANSPORTATION", 12),
    ("  1.5 PROBLEM STATEMENT", 13),
    ("  1.6 OBJECTIVES OF THE DISSERTATION", 13),
    ("  1.7 SCOPE AND BOUNDARIES OF THE WORK", 14),
    ("  1.8 ORGANIZATION OF THE DISSERTATION", 14),
    ("CHAPTER 2: LITERATURE REVIEW AND THEORETICAL FOUNDATIONS", 15),
    ("  2.1 EVOLUTION OF TRAFFIC SIGNAL CONTROL SYSTEMS", 15),
    ("  2.2 COMPARATIVE ANALYSIS: FIXED-TIME, ACTUATED, AND ADAPTIVE SYSTEMS", 16),
    ("  2.3 ARTIFICIAL INTELLIGENCE & REINFORCEMENT LEARNING IN TRAFFIC CONTROL", 17),
    ("  2.4 MULTI-AGENT SYSTEMS (MAS) ARCHITECTURES AND REASONING", 18),
    ("  2.5 IOT NETWORKING PROTOCOLS: MQTT VS. COAP VS. HTTP/REST", 19),
    ("  2.6 WEBSOCKET PROTOCOL AND REAL-TIME TELEMETRY STREAMING", 20),
    ("  2.7 MICRO-SIMULATION METHODOLOGIES: ECLIPSE SUMO AND TRACI PROTOCOL", 21),
    ("  2.8 SAFETY CONSTRAINTS, CLEARANCE INTERVALS, AND DILEMMA ZONES", 21),
    ("  2.9 SUMMARY OF RESEARCH GAPS", 22),
    ("CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN METHODOLOGY", 23),
    ("  3.1 OVERALL SYSTEM ARCHITECTURAL BLUEPRINT", 23),
    ("  3.2 AUTONOMOUS 5-AGENT PIPELINE SPECIFICATION", 24),
    ("  3.3 CLOSED-LOOP STATE MACHINE & CLEARANCE TIMING", 27),
    ("  3.4 EMERGENCY VEHICLE PREEMPTION CORRIDOR DESIGN", 28),
    ("  3.5 NETWORK ARCHITECTURE AND COMMUNICATION TOPOLOGY", 29),
    ("  3.6 MQTT BROKER CONFIGURATION AND MESSAGE SCHEMAS", 30),
    ("  3.7 WEBSOCKET FULL-DUPLEX TELEMETRY PIPELINE", 31),
    ("  3.8 RESTFUL API ENDPOINT SPECIFICATIONS", 32),
    ("  3.9 HARDWARE INTERFACE AND GPIO ACTUATION SCHEMATICS", 33),
    ("CHAPTER 4: IMPLEMENTATION AND HARDWARE-SOFTWARE INTEGRATION", 34),
    ("  4.1 DEVELOPMENT ENVIRONMENT AND TECHNOLOGY STACK", 34),
    ("  4.2 SIMULATION LAYER SETUP (SUMO & TRACI INTEGRATION)", 35),
    ("  4.3 BACKEND SYSTEM IMPLEMENTATION (FASTAPI & PYDANTIC)", 36),
    ("  4.4 COGNITIVE AGENTS IMPLEMENTATION DETAILS", 37),
    ("  4.5 NETWORKING AND PROTOCOL IMPLEMENTATION", 39),
    ("  4.6 PHYSICAL HARDWARE PROTOTYPE CONSTRUCTION (ESP32)", 41),
    ("  4.7 CYBER-COMMAND 2.0 TACTICAL OPERATOR DASHBOARD", 43),
    ("CHAPTER 5: EXPERIMENTAL RESULTS, PERFORMANCE ANALYSIS, AND DISCUSSION", 45),
    ("  5.1 EXPERIMENTAL SETUP AND TEST BENCH CONFIGURATION", 45),
    ("  5.2 TEST SCENARIOS AND TRAFFIC DEMAND PROFILES", 46),
    ("  5.3 TRAFFIC EFFICIENCY METRIC COMPARISONS", 47),
    ("  5.4 NETWORKING PERFORMANCE & LATENCY EVALUATION", 49),
    ("  5.5 HARDWARE PROTOTYPE RELIABILITY & ACTUATION ACCURACY", 50),
    ("  5.6 SAFETY CONSTRAINTS VALIDATION & ZERO-CONFLICT VERIFICATION", 50),
    ("  5.7 COMPARATIVE SUMMARY: EXISTING VS. PROPOSED AGENTIC SYSTEM", 51),
    ("CHAPTER 6: CONCLUSION AND FUTURE SCOPE", 52),
    ("  6.1 CONCLUSION AND KEY CONTRIBUTIONS", 52),
    ("  6.2 LIMITATIONS OF THE STUDY", 53),
    ("  6.3 FUTURE RESEARCH DIRECTIONS", 53),
    ("REFERENCES / BIBLIOGRAPHY", 54),
    ("APPENDIX: SAMPLE TELEMETRY DATA, PROTOCOL SCHEMAS, AND SYSTEM LOGS", 55)
]

# -------------------------------------------------------------------------
# LIST OF TABLES
# -------------------------------------------------------------------------
LIST_OF_TABLES = [
    ("Table 2.1", "Comparative Evaluation Matrix of Traffic Control Paradigms", 16),
    ("Table 2.2", "Detailed Protocol Benchmark: MQTT vs. CoAP vs. HTTP/REST in IoT Networking", 19),
    ("Table 3.1", "Autonomous 5-Agent Cognitive Pipeline Input-Output Specification", 26),
    ("Table 3.2", "Formal Phase Conflict and Mutual Exclusion Matrix", 27),
    ("Table 3.3", "MQTT Publish/Subscribe Topic Hierarchy and Quality of Service (QoS)", 30),
    ("Table 3.4", "ESP32 GPIO Pin Assignment and Signal Phase Mapping", 33),
    ("Table 4.1", "Hardware and Software Technology Stack Specifications", 34),
    ("Table 4.2", "Pydantic Domain Telemetry Data Models and Field Types", 37),
    ("Table 4.3", "GLIDE Optimization Agent Decision Rules and Allocation Boundaries", 38),
    ("Table 5.1", "Evaluation Traffic Flow Profiles and Approach Volume Configurations", 46),
    ("Table 5.2", "Comprehensive Delay and Throughput Performance Comparison", 48),
    ("Table 5.3", "End-to-End Network Protocol Latency and Jitter Benchmarks", 49),
    ("Table 5.4", "Comprehensive Architectural Comparison: Legacy vs Proposed System", 51)
]

# -------------------------------------------------------------------------
# LIST OF FIGURES
# -------------------------------------------------------------------------
LIST_OF_FIGURES = [
    ("Fig. 1.1", "Urban Motorization Growth vs. Commuter Delay in Metropolitan Corridors", 10),
    ("Fig. 2.1", "Chronological Evolution of Traffic Signal Control Architectures", 15),
    ("Fig. 3.1", "Three-Tiered Distributed System Architecture of the Agentic AI Traffic Platform", 23),
    ("Fig. 3.2", "Sequential Autonomous 5-Agent Reasoning and Validation Pipeline", 25),
    ("Fig. 3.3", "Deterministic Clearance State Machine Enforcing Physical Transition Invariants", 27),
    ("Fig. 3.4", "Campus IoT and Distributed Computer Networking Topology", 29),
    ("Fig. 4.1", "Hardware Pinout Schematic: ESP32 GPIO Actuation to 12-LED Physical Junction Model", 41),
    ("Fig. 4.2", "Eclipse SUMO Microscopic Simulation Network and Real-Time TraCI Vehicle Telemetry", 43),
    ("Fig. 4.3", "Cyber-Command 2.0 Tactical Operator Cockpit: Agent Reasoning Stream and HUD Analytics", 44),
    ("Fig. 5.1", "Benchmark Delay Comparison across Progressively Escalating Demand Profiles", 47),
    ("Fig. 5.2", "Dynamic Approach Queue Dissipation Following Heavy Inflow Shock", 48),
    ("Fig. 5.3", "Round-Trip Network Protocol Latency Benchmarks and Watchdog Safety Margin", 49)
]

# -------------------------------------------------------------------------
# REFERENCES (Alphabetical Order - Rule 14)
# -------------------------------------------------------------------------
REFERENCES = [
    "Al-Turki, M., Jamous, R., and Sababa, H. (2020), 'IoT-Enabled Intelligent Traffic Management System Using MQTT and Edge Computing,' IEEE Internet of Things Journal, Vol. 7, No. 8, pp. 7114-7125.",
    "Banks, J., Carson, J. S., Nelson, B. L., and Nicol, D. M. (2014), Discrete-Event System Simulation, 5th Edition, Pearson Education, Upper Saddle River, NJ.",
    "Chai, C., and Wong, Y. D. (2015), 'Micro-Simulation of Vehicle-Pedestrian Conflicts at Signalized Crosswalks,' Accident Analysis & Prevention, Vol. 69, pp. 87-97.",
    "Eclipse Foundation (2024), SUMO - Simulation of Urban MObility: TraCI Protocol Specification Version 1.18, Eclipse Manual Series, Germany.",
    "Federal Highway Administration (2016), Traffic Signal Timing Manual, 2nd Edition, Report No. FHWA-HOP-16-042, U.S. Department of Transportation, Washington, DC.",
    "Gartner, N. H., Pooran, F. J., and Andrews, C. M. (2001), 'Implementation of the OPAC Adaptive Control Strategy in a Real-Time Traffic Network,' Transportation Research Record, Vol. 1776, No. 1, pp. 195-200.",
    "Hunt, P. B., Robertson, D. I., Bretherton, R. D., and Winton, R. I. (1981), 'SCOOT - A Traffic Responsive Method of Coordinating Signals,' TRRL Laboratory Report LR 1014, Transport and Road Research Laboratory, Crowthorne, UK.",
    "Institute of Transportation Engineers (ITE) (2020), Determining Traffic Signal Change and Clearance Intervals: An ITE Recommended Practice, Washington, DC.",
    "Koonce, P., and Rodegerdts, L. (2008), Traffic Signal Timing Manual, Federal Highway Administration, Publication FHWA-HOP-08-024.",
    "Krajzewicz, D., Erdmann, J., Behrisch, M., and Bieker, L. (2012), 'Recent Development and Applications of SUMO - Simulation of Urban MObility,' International Journal on Advances in Systems and Measurements, Vol. 5, No. 3&4, pp. 128-138.",
    "Lowrie, P. R. (1982), 'The Sydney Co-Ordinated Adaptive Traffic System - Principles, Methodology, Algorithms,' Proceedings of the International Conference on Road Traffic Signalling, IEE, London, pp. 67-70.",
    "OASIS Standard (2019), MQTT Version 5.0 Specification, OASIS Committee Specification 02, Edited by A. Banks and E. Gupta.",
    "OpenAPI Initiative (2021), OpenAPI Specification v3.1.0, Linux Foundation Collaborative Projects, San Francisco, CA.",
    "Prabhu, K., and Sundaram, M. (2022), 'Computer Networking Architectures for Smart Transportation and Low-Latency V2I Systems,' Journal of Network and Computer Applications, Vol. 204, pp. 103412.",
    "Robertson, D. I. (1969), 'TRANSYT: A Traffic Network Study Tool,' Road Research Laboratory Report LR 253, Crowthorne, Berkshire.",
    "Roess, R. P., Prassas, E. S., and McShane, W. R. (2019), Traffic Engineering, 5th Edition, Pearson Higher Education, Hoboken, NJ.",
    "Russell, S., and Norvig, P. (2020), Artificial Intelligence: A Modern Approach, 4th Edition, Pearson, London.",
    "Tan, K. L., and Kumar, P. (2023), 'Decentralized Multi-Agent Reinforcement Learning vs Rule-Based Gating in Urban Intersections,' IEEE Transactions on Intelligent Transportation Systems, Vol. 24, No. 6, pp. 6140-6153.",
    "Tiangolo, S. (2024), FastAPI Framework Documentation and Reference Manual, encode/starlette open-source community.",
    "Transportation Research Board (TRB) (2016), Highway Capacity Manual: A Guide for Multimodal Mobility Analysis (HCM 6th Edition), National Academies of Sciences, Engineering, and Medicine, Washington, DC.",
    "Wang, Y., and Cai, Z. (2021), 'WebSocket Protocol Performance Benchmarks in Microservice Architectures,' IEEE Software, Vol. 38, No. 4, pp. 44-52.",
    "Webster, F. V. (1958), 'Traffic Signal Settings,' Road Research Technical Paper No. 39, Her Majesty's Stationery Office, London.",
    "Wooldridge, M. (2009), An Introduction to MultiAgent Systems, 2nd Edition, John Wiley & Sons, Chichester, West Sussex.",
    "Zheng, G., Xiong, Z., Zang, X., Yue, J., Wei, H., Zhang, M., and Li, Z. (2019), 'Learning Phase Coordination for Large-Scale Traffic Signal Control,' Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining, pp. 2163-2172.",
    "Zhou, M., Qu, X., and Li, X. (2022), 'A Survey on Multi-Agent Reinforcement Learning for Urban Traffic Signal Control,' IEEE Transactions on Intelligent Transportation Systems, Vol. 23, No. 8, pp. 10128-10145."
]
