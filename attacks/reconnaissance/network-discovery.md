# Network Reconnaissance and Discovery

## 1. Overview

This experiment focuses on network reconnaissance within the Mini-SOC laboratory environment.

The objective is to identify active machines, discover exposed ports, and enumerate network services before conducting further security tests.

All activities are performed within an authorized virtual laboratory.

## 2. Laboratory Environment

| Machine | Operating System | IP Address | Role |
|---|---|---|---|
| Attacker | Kali Linux | 192.168.122.198 | Network scanning |
| Victim | Ubuntu 22.04 | 192.168.122.20 | Target machine |
| Wazuh Server | Ubuntu Server 22.04 | 192.168.122.10 | Security monitoring |

## 3. Network Discovery

The first step consists of identifying active hosts within the laboratory network.

Command executed on Kali Linux:

```bash
nmap -sV 192.168.122.0/24
```

### Observation

The scan identified the Ubuntu victim machine at `192.168.122.20`.

## 4. Port Scanning and Service Enumeration

After identifying the target, a complete TCP port scan was performed to discover accessible services.

```bash
nmap -sV -p- 192.168.122.20
```

### Observation

The scan identified TCP port 22 as open, indicating that the SSH service was accessible on the victim machine.

## 5. Results

| Test | Result | Status |
|---|---|---|
| Network discovery | Victim identified | Completed |
| Port scanning | TCP port 22 identified | Completed |
| Service identification | SSH service identified | Completed |

## 6. Security Relevance

Network reconnaissance can help security teams identify exposed services and investigate potentially suspicious scanning activities.

Monitoring network activity can help organizations identify:

- Unexpected network scans.
- Unauthorized service discovery.
- Exposed services.
- Potential attack preparation activities.

## 7. Conclusion

The reconnaissance phase successfully identified the victim machine and its accessible SSH service.

These results provided the information required for the subsequent SSH brute-force simulation.

## 8. Ethical Disclaimer

This experiment was conducted exclusively within an authorized virtual laboratory for educational and cybersecurity research purposes.
