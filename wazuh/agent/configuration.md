# Wazuh Agent Installation and Configuration

This document describes the installation, configuration and enrollment of the Wazuh agent on the Ubuntu victim machine in the Mini-SOC laboratory.

**Implementation status:** This document defines the installation procedure. Mark steps as completed only after verifying them on the virtual machine.

## 1. Lab environment

| Parameter | Value |
|---|---|
| Host operating system | Fedora 44 |
| Virtualization | KVM/QEMU with virt-manager |
| Hostname | victime |
| Operating system | Ubuntu 22.04 LTS |
| Planned lab IP | `192.168.122.20` |
| Wazuh server | `192.168.122.10` |
| Network | Isolated libvirt network |
| Allocated memory | 2 GB |
| Role | Monitored endpoint |

The Wazuh server runs the central components, while the victim machine runs the Wazuh agent.

The agent collects security events from the victim and forwards them to the Wazuh server for analysis.

**Important:** The IP addresses above are the retained lab addressing plan. Verify the actual addresses configured on the isolated KVM network before executing the commands. Do not confuse the isolated network with the libvirt NAT network.

## 2. Network connectivity

Before installing the agent, verify that both machines are connected to the same isolated libvirt network.

On the victim machine, identify the network interfaces:

```bash
ip -br address
ip route
```

Confirm that the victim uses the expected lab address.

Test connectivity to the Wazuh server:

```bash
ping -c 4 192.168.122.10
```

A successful response confirms basic IP connectivity.

The Wazuh agent requires the following server ports:

| Port | Protocol | Purpose |
|---|---|---|
| 1514 | TCP | Agent communication |
| 1515 | TCP | Agent enrollment |

Check connectivity to these ports:

```bash
nc -zv 192.168.122.10 1514
nc -zv 192.168.122.10 1515
```

If `nc` is unavailable, install it:

```bash
sudo apt update
sudo apt install -y netcat-openbsd
```

A failed connection does not necessarily mean the agent is incorrectly configured. Check the server services, listening ports and firewall rules.

## 3. Prepare Ubuntu

All following commands in this section must be executed on the victim machine.

Update the package index:

```bash
sudo apt update
```

Install the required utilities:

```bash
sudo apt install -y curl gnupg apt-transport-https
```

Check the operating system:

```bash
lsb_release -a
```

Verify the hostname:

```bash
hostnamectl
```

The expected hostname is `victime`.

## 4. Add the official Wazuh repository

Import the official Wazuh GPG key:

```bash
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH \
| sudo gpg --no-default-keyring \
--keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
```

Set the correct permissions:

```bash
sudo chmod 644 /usr/share/keyrings/wazuh.gpg
```

Add the Wazuh APT repository:

```bash
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
| sudo tee /etc/apt/sources.list.d/wazuh.list
```

Update the package index:

```bash
sudo apt update
```

Check the available agent version:

```bash
apt-cache policy wazuh-agent
```

**Version compatibility:** The installed agent version must not be newer than the Wazuh manager version. Check the manager version before installing the agent.

On the Wazuh server, execute:

```bash
sudo /var/ossec/bin/wazuh-control info
```

Select a compatible agent package version if necessary.

## 5. Install the Wazuh agent

Install the agent and specify the Wazuh manager address and agent name:

```bash
sudo env WAZUH_MANAGER="192.168.122.10" \
WAZUH_AGENT_NAME="victime" \
apt-get install -y wazuh-agent
```

The installation process creates the Wazuh agent configuration and service files.

The agent is installed in:

```text
/var/ossec/
```

Its main configuration file is:

```text
/var/ossec/etc/ossec.conf
```

## 6. Configure the Wazuh manager address

Open the agent configuration file:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Locate the `<client>` section and verify that it contains the correct manager address:

```xml
<client>
  <server>
    <address>192.168.122.10</address>
    <port>1514</port>
    <protocol>tcp</protocol>
  </server>
</client>
```

Keep the existing configuration sections, including log collection, system inventory and file integrity monitoring. Modify only the relevant manager address and communication settings.

Save the file and exit the editor.

## 7. Enable and start the agent

Reload systemd:

```bash
sudo systemctl daemon-reload
```

Enable the agent at startup:

```bash
sudo systemctl enable wazuh-agent
```

Start the service:

```bash
sudo systemctl start wazuh-agent
```

Check its status:

```bash
sudo systemctl status wazuh-agent
```

The expected status is:

```text
Active: active (running)
```

## 8. Verify agent enrollment

### 8.1 Check the agent service

On the victim:

```bash
sudo /var/ossec/bin/wazuh-control status
```

### 8.2 Inspect agent logs

To inspect recent agent activity:

```bash
sudo tail -n 50 /var/ossec/logs/ossec.log
```

Look for messages indicating successful connection and enrollment.

### 8.3 Verify from the Wazuh server

On the Wazuh server, execute:

```bash
sudo /var/ossec/bin/agent_control -lc
```

This command lists the registered agents and their connection status.

The victim should appear in the list with the name `victime` and an active status.

### 8.4 Verify from the dashboard

Open the Wazuh dashboard:

```text
https://192.168.122.10
```

Navigate to:

**Agents management → Summary**

Verify that:

- The agent `victime` appears in the list.
- Its IP address matches the configured lab address.
- Its status is `Active`.
- The agent is communicating with the Wazuh server.

## 9. Test security event collection

After successful enrollment, generate a harmless authentication failure on the victim.

For example:

```bash
ssh invaliduser@localhost
```

Enter an incorrect password if prompted.

Inspect the authentication log:

```bash
sudo tail -n 20 /var/log/auth.log
```

This confirms that the operating system has generated an authentication event.

Check the Wazuh dashboard for the corresponding security event or alert.

Note that collecting an event and generating a Wazuh alert are different operations. An alert is generated only when the event matches a detection rule.

## 10. Troubleshooting

### Agent service is not running

Check the service:

```bash
sudo systemctl status wazuh-agent
```

Inspect the logs:

```bash
sudo journalctl -u wazuh-agent -n 50 --no-pager
```

### Agent cannot connect to the server

Verify the manager address:

```bash
sudo grep -A5 '<client>' /var/ossec/etc/ossec.conf
```

Test connectivity:

```bash
ping -c 4 192.168.122.10
nc -zv 192.168.122.10 1514
nc -zv 192.168.122.10 1515
```

Verify that the Wazuh manager is running and that the required ports are listening.

### Agent is not enrolled

Check the agent logs:

```bash
sudo tail -n 100 /var/ossec/logs/ossec.log
```

Verify that:

- The Wazuh manager is operational.
- TCP port 1515 is reachable for enrollment.
- The configured manager address is correct.
- The server firewall allows enrollment traffic.

### Agent is disconnected

Restart the agent:

```bash
sudo systemctl restart wazuh-agent
```

Then check its status again:

```bash
sudo systemctl status wazuh-agent
```

## 11. Evidence to add

Save screenshots in:

`docs/screenshots/wazuh-dashboard/`

Suggested evidence:

- Victim network configuration.
- Successful Wazuh agent installation.
- Agent service showing `active (running)`.
- Agent enrollment confirmation on the Wazuh server.
- Victim listed as `Active` in the dashboard.
- A collected authentication event.

Do not include passwords, private keys or sensitive authentication information in screenshots.

## 12. Implementation checklist

- [ ] Verify the victim's IP address.
- [ ] Verify connectivity to the Wazuh server.
- [ ] Add the official Wazuh repository.
- [ ] Check agent and manager version compatibility.
- [ ] Install the Wazuh agent.
- [ ] Configure the manager address.
- [ ] Enable and start the agent service.
- [ ] Verify successful enrollment.
- [ ] Confirm that the agent appears as Active.
- [ ] Generate and verify a test authentication event.
- [ ] Save implementation screenshots.

## 13. Next step

After successful agent deployment, proceed with the attack simulation scenarios:

- [Nmap — Network Reconnaissance](../../attacks/reconnaissance/nmap.md)
- [Nikto — Web Server Scanning](../../attacks/web-scan/nikto.md)
- [Hydra — SSH Brute Force Simulation](../../attacks/brute-force/hydra.md)

## References

- [Wazuh — Deploying agents on Linux endpoints](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-linux.html)
- [Wazuh — Agent enrollment](https://documentation.wazuh.com/current/user-manual/agent/agent-enrollment/index.html)
- [Wazuh — Linux agent enrollment configuration](https://documentation.wazuh.com/current/user-manual/agent/agent-enrollment/enrollment-methods/via-agent-configuration/linux-endpoint.html)
- [Wazuh — Agent enrollment requirements](https://documentation.wazuh.com/current/user-manual/agent/agent-enrollment/requirements.html)
