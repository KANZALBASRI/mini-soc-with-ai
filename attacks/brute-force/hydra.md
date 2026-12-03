# SSH Brute-Force Simulation with Hydra

## 1. Objective

This experiment simulates an SSH brute-force attack using Hydra from the Kali Linux machine against the Ubuntu victim.

The objective is to:
- Understand how repeated SSH authentication attempts work.
- Generate controlled failed login attempts.
- Examine SSH authentication logs on the victim.
- Verify whether Wazuh collects and detects suspicious authentication activity.
- Evaluate the usefulness of security alerts for identifying potential brute-force attacks.

## 2. Lab Environment

| Machine | Role | IP address |
|---|---|---|
| Kali Linux | Attacker | `192.168.56.30` (planned) |
| Ubuntu Server | Wazuh Manager | `192.168.56.10` (planned) |
| Ubuntu | Victim / SSH server | `192.168.56.20` (planned) |

These addresses are planned values. Verify the actual network configuration before executing the experiment.

## 3. MITRE ATT&CK Mapping

- **Tactic:** Credential Access (TA0006)
- **Technique:** Brute Force (T1110)
- **Sub-technique:** Password Guessing (T1110.001)

Hydra automates authentication attempts using a predefined list of candidate passwords.

## 4. Prerequisites

The victim must have:
- Ubuntu installed.
- OpenSSH server installed and running.
- Wazuh agent installed and connected to the manager.

### 4.1 Verify SSH on the Victim

Check the SSH service:

```bash
sudo systemctl status ssh
```

If OpenSSH Server is not installed:

```bash
sudo apt update
sudo apt install openssh-server -y
```

Enable and start SSH:

```bash
sudo systemctl enable --now ssh
```

Check that SSH is listening:

```bash
sudo ss -lntp | grep ':22'
```

### 4.2 Create a Dedicated Test Account

Create a laboratory-only account:

```bash
sudo adduser soc-test
```

Assign it a temporary laboratory password when prompted.

This account must not contain personal information or reuse any real password. Do not add it to the sudo group.

Verify the account:

```bash
id soc-test
```

Keep this account dedicated to the experiment.

### 4.3 Verify Connectivity

On Kali, define the victim address:

```bash
TARGET="192.168.56.20"
```

Check connectivity:

```bash
ping -c 4 "$TARGET"
```

Check SSH availability:

```bash
nc -zv "$TARGET" 22
```

Use the verified victim IP address.

### 4.4 Install Hydra on Kali

Check whether Hydra is installed:

```bash
hydra -h
```

If necessary:

```bash
sudo apt update
sudo apt install hydra -y
```

## 5. Controlled Brute-Force Simulation

The experiment uses a small password list containing deliberately incorrect test values. It is restricted to the dedicated `soc-test` account.

### 5.1 Create a Test Password List

On Kali:

```bash
mkdir -p ~/mini-soc-results/hydra
cd ~/mini-soc-results/hydra
```

Create a small test list:

```bash
cat > test-passwords.txt <<'EOF'
WrongLabPassword1!
WrongLabPassword2!
WrongLabPassword3!
EOF
```

The list is intentionally small to limit the number of authentication attempts.

### 5.2 Execute the Simulation

Run the following command from Kali:

```bash
hydra -l soc-test \
  -P test-passwords.txt \
  -t 1 \
  -W 3 \
  -f \
  "ssh://$TARGET"
```

Options:
- `-l`: Specifies the dedicated test username.
- `-P`: Specifies the password list.
- `-t 1`: Uses one parallel task to limit request intensity.
- `-W 3`: Sets the wait time for network responses.
- `-f`: Stops after a successful login is found.
- `ssh://`: Specifies the SSH service.

The test list contains only incorrect values, so the expected outcome is unsuccessful authentication attempts.

Do not increase the attempt rate or use this procedure against accounts outside the laboratory.

## 6. Wazuh Monitoring and Investigation

SSH authentication activity provides useful information for investigating possible brute-force attacks.

### 6.1 Inspect SSH Logs on the Victim

On Ubuntu, inspect the authentication log:

```bash
sudo tail -n 50 /var/log/auth.log
```

Alternatively, inspect SSH service logs:

```bash
sudo journalctl -u ssh --since "10 minutes ago"
```

Look for:
- Failed password messages.
- Invalid user messages.
- Repeated authentication failures.
- Source IP addresses.
- Authentication successes or failures.

### 6.2 Verify Wazuh Agent Status

Check the agent:

```bash
sudo systemctl status wazuh-agent
```

Inspect its logs:

```bash
sudo tail -n 50 /var/ossec/logs/ossec.log
```

Wazuh normally monitors Linux authentication logs through its standard agent configuration. Verify that `/var/log/auth.log` is being collected before relying on the experiment.

### 6.3 Investigate Events in the Wazuh Dashboard

1. Open the Wazuh dashboard.
2. Navigate to Security Events.
3. Select the time range corresponding to the experiment.
4. Filter events associated with the victim agent.
5. Search for SSH authentication failures.
6. Examine the source IP, username, event description, and rule ID.

Check whether Wazuh generates alerts for repeated failed authentication attempts.

### 6.4 Detection Considerations

A single failed SSH login is not necessarily a brute-force attack.

A sequence of repeated failures from the same source may indicate suspicious authentication activity.

Wazuh can use its existing authentication-related rules and frequency-based detection capabilities to identify repeated failures. The exact alert depends on the installed ruleset, configuration, and observed event sequence.

Do not assume that an alert was generated until it is visible in the dashboard.

## 7. Results and Analysis

Complete this table after executing the experiment.

| Observation | Actual result |
|---|---|
| SSH service accessible | To be completed |
| Test account created | To be completed |
| Authentication attempts generated | To be completed |
| Failed login entries in SSH logs | To be verified |
| Logs collected by Wazuh | To be verified |
| Wazuh security alert generated | To be verified |
| Detection rule ID | To be completed, if applicable |
| Source IP identified | To be verified |

### Analysis

The experiment demonstrates how repeated authentication failures can be generated and investigated in a controlled environment.

From a SOC perspective, authentication logs are important sources of information for identifying suspicious login activity.

Wazuh can help centralize these events and identify patterns associated with brute-force attempts, provided that the relevant logs and detection rules are configured.

## 8. Cleanup

After completing the experiment, remove the temporary test account if it is no longer needed.

On Ubuntu:

```bash
sudo deluser --remove-home soc-test
```

On Kali, remove the temporary password list if it is no longer required:

```bash
rm ~/mini-soc-results/hydra/test-passwords.txt
```

Keep any required experiment output separately for the final report, without storing passwords or sensitive credentials.

## 9. Evidence and Screenshots

Evidence will be collected during the final testing phase.

Recommended evidence:
- Hydra execution output.
- SSH authentication log entries.
- Wazuh dashboard showing related authentication events.
- Wazuh alert details and rule ID, if generated.

Save screenshots in:

```text
docs/screenshots/attacks/
```

Never include real credentials or sensitive authentication information in the repository.

## 10. Conclusion

This experiment demonstrates a controlled SSH brute-force simulation using Hydra.

It illustrates how repeated failed authentication attempts can be investigated through Linux authentication logs and centralized using Wazuh.

The experiment also provides a basis for evaluating the SOC's ability to identify suspicious authentication patterns.
