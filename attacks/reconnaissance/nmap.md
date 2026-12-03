# Network Reconnaissance with Nmap

## 1. Objective

This experiment demonstrates network reconnaissance using Nmap from the Kali Linux attacker VM against the Ubuntu victim VM in the isolated Mini-SOC laboratory.

The objective is to:
- Identify active hosts and accessible ports.
- Discover services running on the victim machine.
- Understand how reconnaissance activity can be investigated in a SOC environment.
- Examine the available logs and determine whether Wazuh records any related security events.

## 2. Lab Environment

| Machine | Role | IP address |
|---|---|---|
| Kali Linux | Attacker | `192.168.56.30` (planned) |
| Ubuntu Server | Wazuh Manager | `192.168.56.10` (planned) |
| Ubuntu | Victim | `192.168.56.20` (planned) |

**Important:** These are the planned addresses. Verify the actual IP addresses and network connectivity before executing the commands.

All scans must remain inside the authorized, isolated laboratory network.

## 3. MITRE ATT&CK Mapping

- **Tactic:** Reconnaissance (TA0043)
- **Technique:** Active Scanning (T1595)

Nmap is used to actively probe the target machine and identify exposed network services.

## 4. Prerequisites

Before starting, verify that:

- Kali Linux is running.
- The Ubuntu victim VM is running.
- The victim and Kali VMs can communicate over the isolated lab network.
- The Wazuh agent is installed and running on the victim.
- The Apache and SSH services are available on the victim, if they are part of the experiment.

On Kali, check Nmap:

```bash
nmap --version
```

If it is not installed:

```bash
sudo apt update
sudo apt install nmap -y
```

Identify the victim's actual IP address on Ubuntu:

```bash
ip -br address
```

Test connectivity from Kali:

```bash
ping -c 4 192.168.56.20
```

Replace the example address if the victim has a different IP.

## 5. Reconnaissance Experiments

Set the target address in Kali:

```bash
TARGET=192.168.56.20
```

Use the verified victim IP, not necessarily the planned address above.

### 5.1 Host Discovery

Check whether the victim is reachable:

```bash
nmap -sn "$TARGET"
```

This performs host discovery without conducting a port scan.

### 5.2 Basic Port Scan

Identify common open TCP ports:

```bash
nmap "$TARGET"
```

Record the open ports and their states.

### 5.3 Service and Version Detection

Identify the services and their versions on the target:

```bash
nmap -sV "$TARGET"
```

This helps determine which network services are exposed.

### 5.4 Scan Specific Ports

If SSH and Apache are enabled on the victim:

```bash
nmap -p 22,80 "$TARGET"
```

Expected services, if configured:

- Port 22: SSH
- Port 80: HTTP (Apache)

The actual results depend on the victim's configuration and firewall rules.

### 5.5 Save Scan Results

Create a directory for experiment results:

```bash
mkdir -p ~/mini-soc-results/nmap
```

Save the results in normal, XML, and grepable formats:

```bash
nmap -sV "$TARGET" \
  -oA ~/mini-soc-results/nmap/service-scan
```

These files can be retained as evidence and used in the project report.

## 6. Wazuh Monitoring and Investigation

After performing the scan, investigate whether the activity generated observable security events.

### On the Ubuntu Victim

Check whether the Wazuh agent is running:

```bash
sudo systemctl status wazuh-agent
```

Inspect the agent log:

```bash
sudo tail -n 50 /var/ossec/logs/ossec.log
```

Check available authentication and system logs:

```bash
sudo journalctl --since "10 minutes ago"
```

If firewall logging is enabled, inspect the corresponding firewall logs as well.

### On the Wazuh Dashboard

1. Open the Wazuh dashboard.
2. Navigate to the Security Events section.
3. Select the appropriate time range.
4. Search for events related to the victim.
5. Examine the available source IP, destination IP, event description, and rule information.

**Important monitoring limitation:** Nmap network probes are not automatically visible to the Wazuh agent merely because it is installed. Wazuh needs relevant telemetry, such as firewall logs, network IDS alerts (for example, Suricata), or another configured source of network events. Therefore, do not claim that Wazuh detected the scan unless an actual event or alert is observed.

## 7. Results and Analysis

Complete this table after executing the experiment.

| Observation | Actual result |
|---|---|
| Victim reachable | To be completed |
| Open ports | To be completed |
| Detected services | To be completed |
| Service versions | To be completed |
| Related Wazuh events | To be verified |
| Wazuh detection rule | To be completed, if applicable |

### Analysis

The Nmap experiment demonstrates how an attacker can gather information about exposed services before attempting further activity.

From a SOC perspective, reconnaissance is useful to investigate because it may indicate early stages of an attack. However, identifying this activity requires appropriate network telemetry and detection rules.

## 8. Evidence and Screenshots

Save screenshots in:

```text
docs/screenshots/attacks/
```

Recommended evidence:

1. Nmap host discovery output.
2. Nmap port scan output.
3. Nmap service detection output.
4. Wazuh dashboard showing related events, if available.
5. Relevant firewall or IDS logs, if configured.

Avoid including passwords, tokens, or other sensitive information in screenshots.

## 9. Conclusion

This experiment demonstrates the use of Nmap for network reconnaissance in an isolated cybersecurity laboratory. It identifies accessible ports and services on the victim machine and provides information that can support security monitoring and investigation.

The experiment also highlights an important SOC requirement: network reconnaissance must be supported by appropriate monitoring sources before it can be reliably detected and investigated through Wazuh.
