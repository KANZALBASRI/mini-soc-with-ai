# SSH Brute-Force Attack Simulation

## 1. Overview

This experiment demonstrates an SSH brute-force attack against the Ubuntu victim machine in the Mini-SOC laboratory environment.

The objective is to simulate unauthorized SSH authentication attempts from the Kali Linux attacker machine and evaluate the ability of Wazuh to monitor and detect suspicious authentication activities.

All experiments are conducted within an isolated virtual laboratory for educational purposes.

## 2. Laboratory Environment

| Machine | Operating System | IP Address | Role |
|---|---|---|---|
| Attacker | Kali Linux | 192.168.122.198 | Attack simulation |
| Victim | Ubuntu 22.04 | 192.168.122.20 | Target machine |
| Wazuh Server | Ubuntu Server 22.04 | 192.168.122.10 | Security monitoring |

## 3. Attack Execution

### 3.1 Network Discovery

The first step consists of identifying active machines within the laboratory network.

Command executed on Kali Linux:

```bash
nmap -sV 192.168.122.0/24
```

**Observation:**

The scan identified the Ubuntu victim machine at `192.168.122.20`.

### 3.2 SSH Service Enumeration

After identifying the victim, a complete TCP port scan was performed to identify exposed services.

```bash
nmap -sV -p- 192.168.122.20
```

**Observation:**

The scan identified TCP port 22 as open, indicating that the SSH service was accessible on the victim machine.

### 3.3 SSH Brute-Force Simulation

Hydra was used to simulate repeated SSH authentication attempts against the victim machine.

Command executed:

```bash
hydra -l victim -P /usr/share/wordlists/rockyou.txt ssh://192.168.122.20
```

**Parameters:**

- `-l victim`: Specifies the target username.
- `-P`: Specifies the password wordlist.
- `rockyou.txt`: Contains candidate passwords.
- `ssh://`: Specifies the SSH protocol and target address.

**Observation:**

Hydra successfully identified a matching password for the test account.

This demonstrates the security risks associated with weak SSH passwords.

*Note: Recovered credentials must never be published in this repository.*

## 4. MITRE ATT&CK Mapping

| Technique ID | Technique | Description |
|---|---|---|
| T1046 | Network Service Discovery | Identification of exposed network services |
| T1110.001 | Password Guessing | Repeated password attempts against SSH authentication |

## 5. Wazuh Detection and Monitoring

The next stage consists of verifying whether Wazuh can detect and report the authentication attempts generated during the simulation.

### 5.1 Authentication Log Monitoring

On the Ubuntu victim machine, SSH authentication events can be inspected using:

```bash
sudo tail -f /var/log/auth.log
```

To identify authentication failures and successful logins:

```bash
sudo grep -E 'Failed password|Accepted password|Invalid user' /var/log/auth.log
```

### 5.2 Wazuh Agent Verification

Verify that the Wazuh agent is running:

```bash
sudo systemctl status wazuh-agent
```

The agent must be active and connected to the Wazuh manager.

### 5.3 Dashboard Analysis

Access the Wazuh dashboard and navigate to:

**Threat Hunting → Events**

Search for SSH-related authentication events and investigate:

- Failed authentication attempts.
- Successful SSH authentication.
- Source IP address.
- Target username.
- Event timestamps.
- Associated Wazuh rule IDs.

The detection results will be documented after validating the corresponding events in the dashboard.

## 6. Experimental Results

| Test | Result | Status |
|---|---|---|
| Network discovery | Victim identified | Completed |
| SSH port scanning | Port 22 identified as open | Completed |
| SSH brute-force simulation | Matching password identified | Completed |
| Authentication log analysis | Awaiting verification | Pending |
| Wazuh event collection | Awaiting verification | Pending |
| Wazuh alert detection | Awaiting verification | Pending |
| Incident response | Not yet tested | Pending |

## 7. Security Recommendations

The experiment demonstrates the importance of implementing appropriate SSH security measures:

- Use strong and unique passwords.
- Disable password authentication when appropriate and use SSH keys.
- Disable direct root login.
- Restrict SSH access to trusted networks.
- Monitor repeated authentication failures.
- Implement appropriate intrusion prevention mechanisms.

## 8. Conclusion

The experiment successfully demonstrated network reconnaissance, SSH service identification, and password-guessing simulation within the Mini-SOC laboratory.

Hydra identified a matching credential for the victim account, demonstrating the potential consequences of weak SSH authentication.

The next objective is to validate the detection of these activities through Wazuh, analyze the generated security alerts, and evaluate possible incident response mechanisms.

## 9. Ethical Disclaimer

This experiment was conducted exclusively within an authorized virtual laboratory for educational and cybersecurity research purposes.

The techniques described must only be used against systems for which explicit authorization has been granted.
