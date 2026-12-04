# SSH Brute-Force Attack Simulation

## 1. Overview

This experiment demonstrates an SSH brute-force attack against the Ubuntu victim machine in the Mini-SOC laboratory.

The objective is to simulate repeated SSH authentication attempts and evaluate the ability of Wazuh to monitor and detect suspicious authentication activities.

## 2. Laboratory Environment

| Machine | Operating System | IP Address | Role |
|---|---|---|---|
| Attacker | Kali Linux | 192.168.122.198 | Attack simulation |
| Victim | Ubuntu 22.04 | 192.168.122.20 | Target machine |
| Wazuh Server | Ubuntu Server 22.04 | 192.168.122.10 | Security monitoring |

## 3. Attack Execution

### 3.1 SSH Service Identification

The reconnaissance phase identified TCP port 22 as open on the victim machine.

See: [Network Discovery](../reconnaissance/network-discovery.md).

### 3.2 SSH Brute-Force Simulation

Hydra was used to simulate repeated SSH authentication attempts against the victim account.

Command executed on Kali Linux:

```bash
hydra -l victim -P /usr/share/wordlists/rockyou.txt ssh://192.168.122.20
```

Parameters:

- `-l victim`: Specifies the target username.
- `-P`: Specifies the password wordlist.
- `rockyou.txt`: Contains candidate passwords.
- `ssh://`: Specifies the SSH protocol and target address.

### Observation

Hydra successfully identified a matching password for the test account.

This demonstrates the security risks associated with weak SSH passwords.

**Security note:** Never publish recovered credentials or reuse them outside the isolated laboratory.

## 4. MITRE ATT&CK Mapping

| Technique ID | Technique | Description |
|---|---|---|
| T1110.001 | Password Guessing | Repeated password attempts against SSH authentication |

## 5. Wazuh Detection and Monitoring

The next stage consists of validating whether Wazuh can detect and report the authentication attempts generated during the simulation.

### 5.1 Authentication Log Analysis

On the Ubuntu victim machine:

```bash
sudo grep -E 'Failed password|Accepted password|Invalid user' /var/log/auth.log
```

To monitor authentication events in real time:

```bash
sudo tail -f /var/log/auth.log
```

### 5.2 Wazuh Agent Verification

Verify that the Wazuh agent is running:

```bash
sudo systemctl status wazuh-agent
```

### 5.3 Dashboard Investigation

Access the Wazuh dashboard and navigate to:

**Threat Hunting → Events**

Investigate:

- Failed authentication attempts.
- Successful SSH authentication.
- Source IP address.
- Target username.
- Event timestamps.
- Associated Wazuh rule IDs.

Record the actual results after validating the events.

## 6. Experimental Results

| Test | Result | Status |
|---|---|---|
| SSH service identification | Port 22 open | Completed |
| Brute-force simulation | Matching credential identified | Completed |
| Authentication log analysis | Awaiting verification | Pending |
| Wazuh event collection | Awaiting verification | Pending |
| Wazuh alert detection | Awaiting verification | Pending |
| Incident response | Not yet tested | Pending |

## 7. Security Recommendations

- Use strong and unique passwords.
- Prefer SSH key-based authentication.
- Disable direct root login.
- Restrict SSH access to trusted networks.
- Monitor repeated authentication failures.
- Implement appropriate intrusion prevention mechanisms.

## 8. Conclusion

The experiment successfully demonstrated SSH password guessing within the Mini-SOC laboratory.

The next objective is to validate Wazuh detection, investigate the generated security events, and evaluate possible incident response mechanisms.

## 9. Ethical Disclaimer

This experiment was conducted exclusively within an authorized virtual laboratory for educational and cybersecurity research purposes.

