# Wazuh Active Response Configuration

## 1. Objective

This document describes the configuration of Wazuh Active Response in the Intelligent Mini-SOC.

The objective is to automatically respond to selected security incidents by temporarily blocking the IP address associated with a detected SSH brute-force attack.

The response mechanism uses Wazuh's built-in `firewall-drop` command.

The configuration is designed to:
- Respond to confirmed SSH brute-force alerts.
- Block the suspicious source IP on the monitored victim machine.
- Limit the blocking period.
- Record response actions for investigation.
- Reduce unnecessary blocking caused by isolated authentication failures.

## 2. Architecture and Response Workflow

The Active Response mechanism follows this workflow:

1. Kali generates repeated SSH authentication failures.
2. Ubuntu records the authentication events.
3. The Wazuh Agent forwards the events to the Manager.
4. Wazuh evaluates the events using its detection rules.
5. Custom rule `100100` identifies a repeated SSH authentication failure pattern.
6. The Wazuh Manager sends an Active Response task to the victim agent.
7. The victim executes `firewall-drop`.
8. The attacker's source IP is temporarily blocked.

### Response Configuration

| Component | Configuration |
|---|---|
| Detection rule | `100100` |
| Attack type | SSH brute force |
| Response command | `firewall-drop` |
| Execution location | Victim agent |
| Blocking duration | 180 seconds |
| Target | Attacker source IP |

## 3. Prerequisites

Before configuring Active Response, verify that:

- The Wazuh Manager is installed and running.
- The Wazuh Agent is connected to the Manager.
- The custom SSH detection rule `100100` has been configured.
- The detection rule has been validated using `wazuh-logtest`.
- The victim is running Ubuntu Linux.
- The attacker and victim communicate through the isolated laboratory network.

**Important:** Active Response should only be enabled after the detection rule has been validated. A false positive could temporarily block a legitimate source IP.

## 4. Configure the Wazuh Manager

The main configuration file is:

```text
/var/ossec/etc/ossec.conf
```

Open it on the Wazuh Manager:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

### 4.1 Verify the Existing Command

Wazuh provides a built-in command named `firewall-drop`.

Check whether it is already defined:

```bash
sudo grep -n -A5 -B2 "firewall-drop" /var/ossec/etc/ossec.conf
```

If the command is already defined, do not add a duplicate definition.

If it is missing, add the following inside an existing `<ossec_config>` section:

```xml
<command>
  <name>firewall-drop</name>
  <executable>firewall-drop</executable>
  <timeout_allowed>yes</timeout_allowed>
</command>
```

The command specifies which executable Wazuh should run and allows the blocking action to be reversed after a timeout.

### 4.2 Configure the Active Response

Add the following block inside the Wazuh Manager's `ossec.conf`:

```xml
<active-response>
  <disabled>no</disabled>
  <command>firewall-drop</command>
  <location>local</location>
  <rules_id>100100</rules_id>
  <timeout>180</timeout>
</active-response>
```

### Configuration Explanation

| Parameter | Value | Description |
|---|---|---|
| `disabled` | no | Enables Active Response |
| `command` | firewall-drop | Executes the firewall blocking command |
| `location` | local | Executes the response on the agent that generated the event |
| `rules_id` | 100100 | Triggers the response for the custom SSH rule |
| `timeout` | 180 | Reverses the temporary block after 180 seconds |

**Why use `location` = `local`?**

The SSH authentication event is generated on the Ubuntu victim. Therefore, the blocking action must execute on that machine, where the suspicious connection is received.

The attacker's IP is extracted from the security event and passed to the response executable.

## 5. Enable Active Response on the Victim

On the Ubuntu victim, open:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Check whether an `<active-response>` section already exists.

If necessary, configure:

```xml
<active-response>
  <disabled>no</disabled>
</active-response>
```

Do not create duplicate sections unnecessarily.

This setting allows the agent to execute Active Response commands received from the Manager.

## 6. Apply the Configuration

### 6.1 Restart the Wazuh Manager

On the Wazuh Server:

```bash
sudo systemctl restart wazuh-manager
```

Verify its status:

```bash
sudo systemctl status wazuh-manager
```

### 6.2 Restart the Wazuh Agent

If the agent configuration was modified, restart it on the victim:

```bash
sudo systemctl restart wazuh-agent
```

Verify:

```bash
sudo systemctl status wazuh-agent
```

### 6.3 Verify Configuration

On the Manager, validate the detection rules:

```bash
sudo /var/ossec/bin/wazuh-analysisd -t
```

Validate Active Response configuration:

```bash
sudo /var/ossec/bin/wazuh-execd -t
```

On the victim, validate its Active Response configuration:

```bash
sudo /var/ossec/bin/wazuh-execd -t
```

Resolve any configuration errors before proceeding.

## 7. Active Response Testing

The actual test will be performed during the final implementation phase.

### 7.1 Generate a Controlled SSH Brute-Force Event

From Kali, execute the controlled Hydra experiment documented in:

```text
attacks/brute-force/hydra.md
```

Use only the dedicated laboratory test account.

### 7.2 Verify Detection

On the Wazuh Dashboard:

1. Open Security Events.
2. Locate the SSH authentication failure events.
3. Verify that custom rule `100100` is triggered.
4. Inspect the source IP address associated with the alert.

### 7.3 Verify the Blocking Action

On the Ubuntu victim, inspect the Active Response log:

```bash
sudo tail -n 50 /var/ossec/logs/active-responses.log
```

Check the firewall configuration:

```bash
sudo iptables -S
```

The firewall rule should reflect the temporary block if the installed response script uses iptables.

The exact firewall backend and resulting rule must be verified on the victim.

### 7.4 Verify Automatic Unblocking

The blocking action is configured for 180 seconds.

After the timeout:
- The temporary blocking rule should be reversed.
- The attacker should be able to reconnect, assuming no other firewall restriction applies.
- The response log should contain the corresponding action information.

## 8. Safety and Operational Considerations

Active Response executes commands with elevated privileges. Therefore, it must be configured carefully.

The following precautions apply:

- Use the isolated Mini-SOC network only.
- Use a dedicated laboratory account.
- Trigger the response only for the custom brute-force detection rule.
- Avoid configuring `location` as `all`, which could affect every monitored agent.
- Use a temporary blocking duration during initial testing.
- Verify that the source IP belongs to the intended attacker VM.
- Keep the Wazuh Manager and other essential infrastructure accessible.
- Preserve a recovery method in case a firewall rule causes unexpected connectivity problems.

Do not enable automatic blocking for every authentication failure.

## 9. Troubleshooting

### Active Response Does Not Execute

Check the agent service:

```bash
sudo systemctl status wazuh-agent
```

Check whether Active Response is enabled:

```bash
sudo grep -A5 "<active-response>" /var/ossec/etc/ossec.conf
```

Inspect the agent logs:

```bash
sudo grep -i "active response\|wazuh-execd" /var/ossec/logs/ossec.log
```

### The Custom Rule Does Not Trigger

Test the rule with:

```bash
sudo /var/ossec/bin/wazuh-logtest
```

Verify:
- The SSH decoder extracts the source IP.
- The parent rule matches the authentication failure.
- The required number of events occurs within the configured timeframe.
- The custom rule ID is `100100`.

### The IP Is Not Blocked

Check:
- Whether the alert contains a valid source IP.
- Whether the Active Response task reaches the agent.
- Whether the `firewall-drop` executable exists.
- Whether the firewall backend is supported and operational.
- Whether the response log contains an error.

## 10. Implementation Status

| Component | Status |
|---|---|
| Custom SSH detection rule | Proposed |
| `firewall-drop` command | To be verified |
| Active Response configuration | Proposed |
| Agent execution | Pending |
| Temporary IP blocking | Pending |
| Automatic unblocking | Pending |
| Dashboard verification | Pending |

## 11. Conclusion

Wazuh Active Response extends the Mini-SOC from passive security monitoring to automated incident response.

When the custom SSH brute-force detection rule is triggered, Wazuh can execute a temporary firewall block on the monitored victim machine.

This configuration demonstrates the response stage of the SOC workflow while maintaining a controlled and reversible approach to incident handling.
