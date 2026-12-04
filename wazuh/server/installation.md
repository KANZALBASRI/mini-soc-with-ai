Wazuh Server Installation
This document describes the deployment of the Wazuh central components on the Mini-SOC server.
Implementation status: This is the installation procedure for the lab. Keep screenshots and command output as evidence, and mark a step as completed only after verifying it on the virtual machine.

1. Lab environment
Parameter	Value
Hostname	wazuh-server
Operating system	Ubuntu Server 22.04 LTS
IP address	192.168.122.10
Network KVM/QEMU, Virtual Machine Manager (virt-manager)
Network range	192.168.122.0/24
Allocated memory	4 GB
Role	Wazuh central components (manager, indexer and dashboard)


The other lab machines are:
Machine	IP address	Role
victime	192.168.122.20	Monitored Ubuntu endpoint
kali-attack	192.168.122.198	Security testing machine


The Wazuh server and monitored endpoint must be able to communicate over the Isolated libvirt network (mini-soc-lab). Internet access is also required during installation to download packages.
2. Architecture overview
For this lab, the Wazuh central components are installed on one machine using the Wazuh all-in-one installation assistant:
- Wazuh server (manager): receives and analyzes events sent by agents, applies detection rules and generates alerts.
- Wazuh indexer: stores and indexes alert data.
- Wazuh dashboard: provides the web interface used to search and visualize security events.
The Wazuh agent is installed separately on the victim machine. Its installation and configuration are documented in [installation.md](../agent/installation.md).
3. Prepare Ubuntu Server
Run the following commands on wazuh-server.

Update the package index and installed packages:
sudo apt update
sudo apt upgrade -y
Install the required download utility:
sudo apt install -y curl
Check the operating system and network configuration:
lsb_release -a
ip -br address
ip route
Confirm that the server uses the expectedIsolated libvirt network (mini-soc-lab) address, 192.168.122.10. If the address is different, correct the VM network configuration before continuing.

Check connectivity to the victim:
ping -c 4 192.168.122.20
A successful ping confirms basic IP connectivity; it does not by itself verify that Wazuh ports are reachable.
4. Install Wazuh central components
The all-in-one installation assistant installs and configures the Wazuh server, indexer and dashboard on the same host.

The commands below follow the official Wazuh 4.14 Quickstart procedure. The version in the download URL is intentional: it selects the 4.14 installation assistant.

Download the assistant and run it:
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
sudo bash ./wazuh-install.sh -a
The installation can take several minutes. Do not close the terminal while the process is running.

At the end, the assistant displays a summary containing the dashboard URL, the administrator username and a generated password. Store the credentials securely. Do not commit passwords, credential archives or private keys to this repository.
Version note: If this lab already has a Wazuh installation, do not run the assistant again without first checking the installed components and planning the change. Reinstallation or version changes can affect existing configuration and data.

5. Verify the installation
Check the status of the central services:
sudo systemctl status wazuh-manager
sudo systemctl status wazuh-indexer
sudo systemctl status wazuh-dashboard
Each service should report active (running).

To enable the services at system startup:
sudo systemctl enable wazuh-manager
sudo systemctl enable wazuh-indexer
sudo systemctl enable wazuh-dashboard
If a service is not running, inspect its logs before attempting a restart:
sudo journalctl -u wazuh-manager -n 50 --no-pager
sudo journalctl -u wazuh-indexer -n 50 --no-pager
sudo journalctl -u wazuh-dashboard -n 50 --no-pager
Check that the dashboard is listening on TCP port 443:
sudo ss -tulpn | grep ':443'
6. Access the Wazuh dashboard
From a browser on a machine that can reach the Isolated libvirt network (mini-soc-lab), open:
https://192.168.122.10
Sign in with the admin username and the generated password shown by the installation assistant.

The browser may display a certificate warning because the installation uses a self-signed certificate. For this isolated lab, verify that the address is the expected server before proceeding. Do not treat this warning as evidence that the dashboard is unavailable.

The dashboard should load after successful authentication.
7. Network ports
The following ports are relevant to the lab deployment. Allow only the traffic required by the topology.
Port	Protocol	Purpose
443	TCP	HTTPS access to the Wazuh dashboard
1514	TCP/UDP	Wazuh agent communication
1515	TCP	Wazuh agent enrollment
55000	TCP	Wazuh server API; administrative/API access


The agent on 192.168.122.20 must be able to reach the Wazuh server on the agent communication and enrollment ports when enrollment is used. The dashboard should be accessed only from trusted lab machines.
8. Troubleshooting
A central service is not active
Inspect the service status and recent logs:
sudo systemctl status wazuh-manager
sudo journalctl -u wazuh-manager -n 100 --no-pager
Replace wazuh-manager with wazuh-indexer or wazuh-dashboard when investigating another component.
The dashboard cannot be reached
Check that the dashboard service is running and listening:
sudo systemctl status wazuh-dashboard
sudo ss -tulpn | grep ':443'
Then verify connectivity from the client machine:
ping -c 4 192.168.122.10
Also verify that the client has an interface connected to the same KVM/QEMU, Virtual Machine Manager (virt-manager).
The agent cannot connect to the server
Check the server and victim IP addresses, then test connectivity from the victim:
ping -c 4 192.168.122.10
Check whether the required ports are listening on the server:
sudo ss -tulpn | grep -E ':(1514|1515)\b'
Confirm that the agent configuration points to 192.168.122.10. Agent-side installation and troubleshooting are covered in the agent documentation.
9. Evidence to add
Save relevant screenshots in [](../../docs/screenshots/) and reference them here when available.

Suggested evidence:
- Successful completion summary from the installation assistant (hide credentials).
- Output showing the three central services as active (running).
- Wazuh dashboard login page.
- Wazuh dashboard home page after authentication.
Do not include passwords, API keys, private keys, or unredacted credential files in screenshots.
10. Next step
After verifying the central components, install and enroll the Wazuh agent on the victim machine:
[installation.md](../agent/installation.md)
References
- Wazuh Quickstart
- Wazuh Installation Guide
- Wazuh Server Installation
