# Web Vulnerability Scanning with Nikto

## 1. Objective

This experiment uses Nikto to assess the HTTP service running on the Ubuntu victim machine.

The objective is to:
- Identify potentially dangerous or misconfigured web server settings.
- Discover accessible files and directories.
- Identify outdated server software and potentially vulnerable components.
- Examine HTTP requests recorded by the Apache server.
- Investigate whether the activity generates relevant events in Wazuh.

## 2. Lab Environment

| Machine | Role | IP address |
|---|---|---|
| Kali Linux | Security testing machine | `192.168.56.30` (planned) |
| Ubuntu Server | Wazuh Manager | `192.168.56.10` (planned) |
| Ubuntu | Web server / victim | `192.168.56.20` (planned) |

These are planned addresses. Verify the actual network configuration before executing the experiment.

The victim must have Apache installed and running.

## 3. MITRE ATT&CK Mapping

- **Tactic:** Reconnaissance (TA0043)
- **Technique:** Active Scanning (T1595)

Nikto sends HTTP requests to the target web server to identify potentially interesting resources and configurations.

## 4. Prerequisites

On the Ubuntu victim, verify Apache:

```bash
sudo systemctl status apache2
```

Check the HTTP service locally:

```bash
curl -I http://localhost
```

On Kali, verify Nikto:

```bash
nikto -Version
```

If it is not installed:

```bash
sudo apt update
sudo apt install nikto -y
```

Identify the victim's actual IP address and test connectivity from Kali:

```bash
ping -c 4 192.168.56.20
```

Verify that the HTTP service is accessible:

```bash
curl -I http://192.168.56.20
```

Replace the example address with the verified victim IP.

## 5. Nikto Scanning Experiments

Set the target URL in Kali:

```bash
TARGET="http://192.168.56.20"
```

Use the verified victim address.

### 5.1 Basic Web Server Scan

Start with a basic scan:

```bash
nikto -h "$TARGET"
```

Nikto checks the web server for potentially interesting files, configurations, and known issues.

### 5.2 Scan with a Specific Port

If Apache is listening on port 80:

```bash
nikto -h "$TARGET" -p 80
```

### 5.3 Save Scan Results

Create a directory for the experiment:

```bash
mkdir -p ~/mini-soc-results/nikto
```

Save the scan output:

```bash
nikto -h "$TARGET" \
  -output ~/mini-soc-results/nikto/nikto-report.txt \
  -Format txt
```

The output can be reviewed later and used in the final project report.

## 6. Wazuh Monitoring and Investigation

Nikto generates HTTP requests that may be recorded by the Apache server. These logs can provide useful information for investigating web scanning activity.

### 6.1 Check Apache Logs on the Victim

Inspect the Apache access log:

```bash
sudo tail -n 50 /var/log/apache2/access.log
```

Inspect the error log:

```bash
sudo tail -n 50 /var/log/apache2/error.log
```

Look for:
- Repeated HTTP requests.
- Requests for unusual paths.
- Requests for potentially sensitive files.
- HTTP response codes such as 403 and 404.
- Requests containing scanner-related user-agent information, when present.

### 6.2 Verify Wazuh Log Collection

Check whether the Wazuh agent is running:

```bash
sudo systemctl status wazuh-agent
```

Inspect the agent configuration:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

If Apache logs are not already monitored, add the following entries inside the existing `<ossec_config>` element:

```xml
<localfile>
  <log_format>apache</log_format>
  <location>/var/log/apache2/access.log</location>
</localfile>

<localfile>
  <log_format>apache</log_format>
  <location>/var/log/apache2/error.log</location>
</localfile>
```

Preserve the rest of the configuration and avoid duplicating existing log-monitoring entries.

Restart the agent after modifying its configuration:

```bash
sudo systemctl restart wazuh-agent
```

### 6.3 Investigate Events in Wazuh

In the Wazuh dashboard:

1. Open the Security Events section.
2. Select the appropriate time range.
3. Filter events associated with the victim agent.
4. Search for Apache-related events.
5. Examine event descriptions, source information, HTTP requests, and rule IDs where available.

**Important:** Collecting Apache logs does not guarantee that Wazuh will classify every Nikto request as a security alert. Specific detection rules or additional analysis may be required.

## 7. Results and Analysis

Complete this table after executing the experiment.

| Observation | Actual result |
|---|---|
| HTTP service accessible | To be completed |
| Server information | To be completed |
| Potentially interesting paths | To be completed |
| HTTP response codes | To be completed |
| Apache logs generated | To be verified |
| Logs collected by Wazuh | To be verified |
| Security alert generated | To be verified |

### Analysis

Nikto helps identify potentially exposed web resources and server misconfigurations.

From a SOC perspective, the generated HTTP requests and Apache logs can support investigations into suspicious web activity. The effectiveness of detection depends on the availability of web server logs and suitable detection rules.

## 8. Evidence and Screenshots

Evidence will be collected during the final testing phase.

Recommended evidence:
- Nikto scan output.
- Apache access log entries generated during the scan.
- Apache error log entries, if relevant.
- Wazuh events associated with the victim.
- Any corresponding security alerts.

Save screenshots in:

```text
docs/screenshots/attacks/
```

## 9. Conclusion

This experiment demonstrates web server assessment using Nikto in an isolated cybersecurity laboratory.

It provides information about potentially exposed resources and web server configurations while illustrating how Apache logs can be integrated into Wazuh for security monitoring and investigation.
