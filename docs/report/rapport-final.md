# Intelligent Mini-SOC with AI-Based Threat Detection

## Table of Contents

1. Introduction
2. System Architecture
3. Implementation
4. Experiments and Results
5. Limitations and Future Work
6. Conclusion

---

# 1. Introduction

## 1.1 Project Context

Cybersecurity threats are becoming increasingly complex, making continuous monitoring and rapid incident detection essential for organizations.

A Security Operations Center (SOC) provides centralized monitoring, analysis, and response to security incidents. However, traditional security monitoring can require significant human resources and time to investigate large volumes of security events.

This project focuses on the implementation of an Intelligent Mini-SOC that integrates Wazuh as a Security Information and Event Management (SIEM) platform with an AI-based analysis component.

## 1.2 Problem Statement

How can a centralized security monitoring system be implemented to detect suspicious activities, analyze security events, and support incident response using SIEM technologies and artificial intelligence?

## 1.3 Project Objectives

The main objectives are:

- Deploy a functional Mini-SOC laboratory.
- Centralize security event collection using Wazuh.
- Monitor activities on monitored machines.
- Simulate common cybersecurity attacks.
- Analyze security events and investigate suspicious activities.
- Explore AI-based techniques for improving threat analysis.
- Study possible incident response mechanisms.

## 1.4 Project Scope

The project focuses on a virtualized environment containing a security monitoring server, a victim machine, and an attacker machine.

The laboratory is designed for educational purposes and authorized security testing.

---

# 2. System Architecture

## 2.1 General Architecture

The Mini-SOC architecture is based on three principal virtual machines:

| Machine | Operating System | IP Address | Role |
|---|---|---|---|
| Wazuh Server | Ubuntu Server 24.04 | 192.168.122.10 | SIEM and centralized monitoring |
| Victim | Ubuntu 24.04 | 192.168.122.20 | Monitored endpoint |
| Attacker | Kali Linux | 192.168.122.198 | Attack simulation |

The machines communicate through a virtual network.

## 2.2 Technologies and Tools

| Technology | Purpose |
|---|---|
| Wazuh | Security monitoring and event analysis |
| Ubuntu Server | Hosting the Wazuh server |
| Ubuntu Desktop/Server | Victim environment |
| Kali Linux | Security testing |
| Nmap | Network reconnaissance |
| Hydra | Password-guessing simulation |
| Nikto | Web server security scanning |
| Python | AI analysis component |
| MITRE ATT&CK | Attack technique classification |
| GNS3 | Network topology simulation, where integrated |

## 2.3 Architecture Components

### Wazuh Server

The Wazuh server acts as the central monitoring component. It receives and analyzes security events collected from monitored endpoints.

### Victim Machine

The victim machine represents a monitored endpoint. Its purpose is to generate system and authentication events that can be collected by the Wazuh agent.

### Attacker Machine

Kali Linux is used to simulate authorized security testing activities, including network reconnaissance and SSH password-guessing attempts.

### AI Analysis Component

The AI component is intended to analyze security-related information and support the identification and interpretation of suspicious activities.

Its implementation and evaluation are described in the following sections.

---

# 3. Implementation

## 3.1 Virtual Machine Deployment

The first implementation phase consists of preparing the virtual machines and configuring their network connectivity.

The laboratory includes:

- Ubuntu Server for Wazuh.
- Ubuntu for the monitored victim.
- Kali Linux for security testing.

The machines are configured to communicate through the virtual network.

## 3.2 Wazuh Server Installation

Wazuh is deployed on the Ubuntu Server machine.

The installation includes the components required for centralized security monitoring:

- Wazuh manager.
- Wazuh indexer.
- Wazuh dashboard.

The dashboard provides an interface for investigating collected security events and monitoring the laboratory.

## 3.3 Wazuh Agent Configuration

The Wazuh agent is installed on the victim machine and configured to communicate with the Wazuh server.

Its role is to collect relevant security events and forward them to the central monitoring infrastructure.

## 3.4 Security Testing Environment

Kali Linux is used to perform authorized security tests against the victim machine.

The selected tools include:

- Nmap for network discovery and service enumeration.
- Hydra for SSH password-guessing simulation.
- Nikto for web server security scanning.

## 3.5 AI Integration

The project includes an AI-based analysis component intended to improve the interpretation of security events.

The component is designed to support:

- Analysis of security-related events.
- Identification of potentially suspicious behavior.
- Classification and prioritization of detected activities.
- Assistance with security event investigation.

The final implementation details, algorithms, datasets, and evaluation results should be documented here according to the actual development performed.

## 3.6 Incident Response

The project also explores incident response mechanisms.

Potential response actions include investigating suspicious events, identifying affected endpoints, and applying appropriate defensive measures.

Automated response capabilities should only be described as implemented after they have been configured and tested successfully.

---

# 4. Experiments and Results

## 4.1 Experimental Methodology

The experimental phase evaluates the laboratory through controlled security testing.

The objective is to generate security-related activities and investigate whether they can be observed through the monitoring infrastructure.

## 4.2 Network Reconnaissance

Nmap was used from Kali Linux to identify active machines and exposed services.

Command:

```bash
nmap -sV 192.168.122.0/24
```

A subsequent full TCP port scan was performed against the victim:

```bash
nmap -sV -p- 192.168.122.20
```

**Observed results:**

- The victim machine was identified at `192.168.122.20`.
- TCP port 22 was identified as open.
- The SSH service was identified as accessible.

## 4.3 SSH Brute-Force Simulation

Hydra was used to simulate repeated SSH authentication attempts against the victim account.

Command:

```bash
hydra -l victim -P /usr/share/wordlists/rockyou.txt ssh://192.168.122.20
```

**Observed result:**

Hydra successfully identified a matching password for the test account.

This experiment demonstrates the risks associated with weak SSH passwords.

The recovered credential is excluded from the project documentation.

### MITRE ATT&CK Mapping

| Technique ID | Technique |
|---|---|
| T1046 | Network Service Discovery |
| T1110.001 | Password Guessing |

## 4.4 Wazuh Detection Analysis

This phase evaluates the collection and detection of security events generated during the experiments.

On the victim machine, SSH authentication logs can be inspected using:

```bash
sudo grep -E 'Failed password|Accepted password|Invalid user' /var/log/auth.log
```

The corresponding events should then be investigated in the Wazuh dashboard.

The analysis should document:

- Whether the authentication events were collected.
- Whether Wazuh generated relevant alerts.
- The associated rule IDs.
- The source IP address.
- Event timestamps.
- The accuracy and relevance of the detection.

**Results:** Complete this section after validating the actual Wazuh events and alerts.

## 4.5 Web Vulnerability Scanning

Nikto is planned for the web security testing phase.

Example command:

```bash
nikto -h http://192.168.122.20
```

The objective is to identify potential web server weaknesses and investigate relevant security events.

**Status:** Results have not yet been documented.

## 4.6 Experimental Summary

| Experiment | Result | Status |
|---|---|---|
| Network discovery | Victim identified | Completed |
| Port scanning | SSH port identified | Completed |
| SSH password guessing | Matching credential identified | Completed |
| Wazuh event collection | Requires validation | Pending |
| Wazuh alert detection | Requires validation | Pending |
| Nikto web scanning | Not yet documented | Pending |
| AI analysis evaluation | Requires documented testing | Pending |
| Incident response testing | Not yet validated | Pending |

---

# 5. Limitations and Future Work

## 5.1 Current Limitations

The project has several areas requiring further development and validation:

- Validation of Wazuh detection across different attack scenarios.
- Development and evaluation of the AI analysis component.
- Testing the accuracy of suspicious activity classification.
- Validation of incident response mechanisms.
- Expansion of the experimental scenarios.

## 5.2 Future Improvements

Potential future improvements include:

- Integrating additional attack detection scenarios.
- Improving AI-based security event analysis.
- Exploring anomaly detection using machine learning.
- Integrating additional MITRE ATT&CK mappings.
- Developing automated incident response workflows.
- Improving dashboards and security reporting.
- Evaluating the system against a wider range of security scenarios.

---

# 6. Conclusion

This project focuses on designing and implementing an Intelligent Mini-SOC using Wazuh and an AI-based analysis component.

The virtual laboratory provides an environment for centralized security monitoring, endpoint event collection, and controlled attack simulation.

The initial experiments demonstrated network reconnaissance, SSH service identification, and password-guessing simulation.

Further validation is required to assess Wazuh detection results, evaluate the AI component, and verify incident response capabilities.

Overall, the project provides a practical foundation for understanding SOC operations, security event analysis, attack detection, and the potential integration of artificial intelligence into cybersecurity monitoring systems.

---

# References

See [Bibliography and References](bibliography/references.md) for the technical documentation, tools, frameworks, and research resources consulted during the project.
