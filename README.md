#  Intelligent Mini-SOC with AI-Based Threat Detection

<p align="center">
  **A Security Operations Center Simulation Project**
  
  Wazuh SIEM · Artificial Intelligence · MITRE ATT&CK · Active Response
</p>

---

##  Project Overview

This project focuses on the design and implementation of an intelligent Mini-Security Operations Center (Mini-SOC) integrating **Wazuh SIEM and Artificial Intelligence** to monitor, detect, and analyze cybersecurity threats within a simulated network environment.

The system is designed to centralize security logs, detect suspicious activities, analyze generated alerts using an AI module, and support automated incident response.

The project combines offensive and defensive security approaches to simulate real-world attack scenarios and evaluate the effectiveness of security monitoring and detection mechanisms.

##  Objectives

The main objectives of this project are:

- Deploy a functional SOC environment using Wazuh.
- Centralize and monitor system security logs.
- Detect suspicious activities and simulated cyberattacks.
- Analyze security alerts using Artificial Intelligence.
- Classify security incidents according to their risk level.
- Integrate automated responses to detected threats.
- Apply the MITRE ATT&CK framework to attack scenarios.

##  System Architecture

The infrastructure consists of three virtual machines running on KVM/QEMU and managed with Virtual Machine Manager (virt-manager), connected through the default libvirt NAT network (virbr0, 192.168.122.0/24).

| Machine | Operating System | IP Address | Role |
|---|---|---|---|
| Wazuh Server | Ubuntu Server 22.04 | `192.168.122.10` | SIEM, Dashboard and AI Analysis |
| Victim | Ubuntu 22.04 | `192.168.122.20` | Monitored Machine |
| Attacker | Kali Linux | `192.168.122.198` | Attack Simulation |

### Architecture Diagram

<!-- Add your architecture diagram here -->

![Mini-SOC Architecture](docs/architecture/network-topology.jpeg)

##  Technologies & Tools

| Category | Technologies |
|---|---|
| SIEM | Wazuh |
| Operating Systems | Ubuntu Server, Ubuntu Desktop, Kali Linux |
| Virtualization |KVM/QEMU, Virtual Machine Manager (virt-manager)|
| Artificial Intelligence | Python, Machine Learning |
| Attack Simulation | Nmap, Nikto, Hydra |
| Security Framework | MITRE ATT&CK |
| Automated Response | Wazuh Active Response |
| Version Control | Git & GitHub |

##  How It Works

The Mini-SOC follows a security monitoring and response workflow:

1. **Log Collection:** The Wazuh Agent collects security events from the victim machine and forwards them to the Wazuh Manager.
2. **Detection:** Wazuh analyzes incoming events using its detection rules.
3. **Alert Generation:** Suspicious activities generate security alerts with associated severity levels.
4. **AI Analysis:** The AI module processes security alerts to identify suspicious patterns, classify risk levels, and provide recommendations.
5. **Incident Response:** Wazuh Active Response can execute configured actions, such as blocking malicious IP addresses.

### Detection Workflow

![Detection Workflow](docs/architecture/workflow.jpeg)

##  Attack Scenarios

The project includes the following simulated attack scenarios in an isolated laboratory environment:

| Attack Scenario | Tool | MITRE ATT&CK |
|---|---|---|
| Network Reconnaissance | Nmap | TA0043 |
| Web Vulnerability Scanning | Nikto | TA0001 (Initial Access context) |
| SSH Brute Force | Hydra | TA0006 |

Each scenario is used to generate security events, observe Wazuh detection capabilities, and evaluate the AI-assisted analysis process.

##  Artificial Intelligence Integration

The AI component aims to improve security alert analysis by providing additional context and classification.

Its main responsibilities include:

- Processing security alerts collected by Wazuh.
- Extracting relevant information and indicators.
- Analyzing suspicious activities.
- Classifying alerts according to their risk level.
- Generating recommendations for incident handling.

The AI module is designed to complement traditional SIEM detection mechanisms rather than replace them.

##  Repository Structure

```text
mini-soc-intelligent-ai/
│
├── README.md
│
├── docs/
│   ├── report/
│   ├── architecture/
│   └── screenshots/
│
├── wazuh/
│   ├── server/
│   ├── agent/
│   ├── rules/
│   └── active-response/
│
├── attacks/
│   ├── reconnaissance/
│   ├── web-scan/
│   └── brute-force/
│
├── ai-module/
│   ├── data/
│   ├── preprocessing/
│   ├── models/
│   ├── detection/
│   └── analysis/
│
├── scripts/
│
└── results/
```

For detailed explanations, installation procedures, configurations, and implementation steps, refer to the documentation in the `docs/` directory.

##  Expected Results

The project aims to demonstrate:

- Successful communication between the Wazuh Server and monitored machine.
- Centralized collection of security logs.
- Detection of simulated network and authentication attacks.
- Visualization of security alerts through the Wazuh Dashboard.
- AI-assisted alert classification and analysis.
- Automated response to selected security incidents.

Actual results and evaluation evidence are documented in the `results/` directory.

##  Future Improvements

Potential improvements include:

- Integration of additional intrusion detection systems such as Suricata.
- Advanced Machine Learning models for anomaly detection.
- Improved threat intelligence integration.
- Enhanced automated incident response.
- Development of a more advanced security monitoring dashboard.

##  References

- [Wazuh Official Documentation](https://documentation.wazuh.com/)
- [MITRE ATT&CK Framework](https://attack.mitre.org/)
- [Python Documentation](https://docs.python.org/3/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)

##  Disclaimer

This project is developed for educational and research purposes.

All attack simulations must be conducted exclusively within an authorized and isolated laboratory environment. Unauthorized testing against external systems is strictly prohibited.

##  Project Authors

**Kanza LBASRI**

Cybersecurity Project — Intelligent Mini-SOC

---

<p align="center">
  **Building a smarter approach to security monitoring and threat detection.**
</p>
