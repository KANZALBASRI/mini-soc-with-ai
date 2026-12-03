# Wazuh Custom Rules

This directory contains custom Wazuh detection rules developed for the Mini-SOC Intelligent project.

## Files

- `custom-rules.xml`: Contains custom XML rules for detecting suspicious security events.

## Detection Rules

### SSH Brute-Force Detection

| Property | Value |
|---|---|
| Rule ID | 100100 |
| Level | 10 |
| Description | Detects repeated SSH authentication failures from the same source IP |
| MITRE ATT&CK | T1110.001 – Password Guessing |

The rule uses event correlation to identify repeated SSH authentication failures within a defined time window.

## Deployment

Copy the custom rule into the Wazuh rules directory, preserving existing local rules:

```bash
sudo cp custom-rules.xml /var/ossec/etc/rules/
```

Validate the rule using:

```bash
sudo /var/ossec/bin/wazuh-logtest
```

After successful validation, restart the Wazuh manager:

```bash
sudo systemctl restart wazuh-manager
```

## Notes

- Ensure that rule IDs do not conflict with existing Wazuh rules.
- Validate custom rules before deploying them.
- Preserve existing Wazuh configuration and local rules.
