# Mini-SOC Intelligent — Architecture

> **Status:** Proposed design. This document describes the target architecture. It does not claim that the virtual machines, network interfaces, Wazuh services, or AI pipeline have already been deployed or tested.

## 1. Project overview

The project aims to build a small Security Operations Center (SOC) laboratory using Wazuh for endpoint monitoring and security-event analysis, controlled attack simulations to generate test events, and a Python module to enrich and analyse selected alerts.

The laboratory will run on a Fedora 44 physical host using KVM/QEMU and libvirt, managed through `virt-manager`.

The infrastructure consists of three virtual machines:
- Kali Linux: attacker machine.
- Ubuntu Server: Wazuh Server with a local Wazuh Agent.
- Ubuntu Server: victim machine with a Wazuh Agent.

## 2. Selected platform

| Element | Selected configuration |
|---|---|
| Physical host operating system | Fedora 44 |
| Virtualization | KVM/QEMU with libvirt |
| VM management | virt-manager |
| Virtual networking | NAT + isolated lab network |
| Central monitoring platform | Wazuh |
| AI / analysis component | Python (planned) |

### Wazuh server operating-system compatibility

Ubuntu Server 22.04 is selected for the Wazuh central components.

The Wazuh Manager, Wazuh Indexer and Wazuh Dashboard will be installed on the same Ubuntu Server virtual machine using a single-node deployment.

Fedora 44 remains the physical host and is responsible for virtualization and virtual network management.

This separation avoids installing the central Wazuh components directly on the physical host.

Official reference:
- https://documentation.wazuh.com/current/quickstart.html

## 3. Logical architecture

The proposed laboratory contains three virtual machines.

| VM | Role | Operating system | Lab-network address |
|---|---|---|---|
| `kali-attacker` | Controlled attack simulation using Nmap, Nikto and Hydra | Kali Linux | `192.168.122.198/24` |
| `wazuh-server` | Wazuh Manager, Indexer, Dashboard, local Wazuh Agent and Python AI module | Ubuntu Server 24.04 | `192.168.122.10/24` |
| `victim` | Monitored endpoint, Apache, SSH and Wazuh Agent | Ubuntu Server 24.04 | `192.168.122.20/24` |

These addresses are proposed static addresses, not detected or configured addresses.

### 3.1 Wazuh central components

The Wazuh Server virtual machine hosts the following components:

- **Wazuh Manager:** receives and analyses events from enrolled agents.
- **Wazuh Indexer:** stores and indexes security alerts and event data.
- **Wazuh Dashboard:** provides the web interface for searching and visualising security events.
- **Wazuh Agent:** monitors the Wazuh Server machine itself.
- **Python AI Module:** analyses selected security alerts and provides additional risk context and recommendations.

The central components will use a single-node deployment suitable for a small laboratory.

### 3.2 Victim machine

The victim machine runs Ubuntu Server 22.04.

Its responsibilities include:
- Hosting Apache and SSH services.
- Generating system and authentication logs.
- Running the Wazuh Agent.
- Forwarding collected security events to the Wazuh Server.

### 3.3 Attacker machine

The attacker machine runs Kali Linux.

It is used exclusively for authorised security testing inside the isolated laboratory.

Planned scenarios include:
- Network reconnaissance using Nmap.
- Web-server scanning using Nikto.
- SSH password-guessing simulation using Hydra.

The attacker machine does not require a Wazuh Agent for the initial implementation.

## 4. Virtual network design

Two libvirt networks will be used for different purposes.

### 4.1 NAT network — Internet connectivity

Use the existing libvirt `default` NAT network.

The commonly used subnet is `192.168.122.0/24`, but the actual configuration must be verified on the Fedora host.

Purpose:
- Download operating-system updates.
- Install packages and dependencies.
- Provide outbound Internet connectivity through Fedora.

The NAT interface will not be used for attack simulations.

### 4.2 Isolated lab network — Internal security traffic

Create a separate libvirt network named `mini-soc-lab`.

| Configuration | Value |
|---|---|
| Network name | `mini-soc-lab` |
| Network type | Isolated |
| Subnet | `192.168.122.0/24` |
| Forwarding | Disabled |
| NAT | Disabled |

Static IP allocation:

| VM | Lab IP |
|---|---|
| Wazuh Server | `192.168.122.10` |
| Victim | `192.168.122.20` |
| Kali Attacker | `192.168.122.198` |

The isolated network is used for:
- Wazuh Agent communication.
- Attack simulations.
- Internal security testing.
- Communication between the three VMs.

### 4.3 VM interface placement

Each virtual machine will have two virtual network interfaces:

- NIC 1 → libvirt NAT (`default`).
- NIC 2 → isolated `mini-soc-lab` network.

The isolated interface will use the static IP address assigned to its VM.

Only the NAT interface should provide the default gateway. No second default gateway should be configured on the isolated interface.

The actual interface names and network configuration must be verified after deployment.

## 5. Event and analysis workflow

The planned data flow is:

1. The attacker performs a controlled scan or authentication test against the victim.
2. The victim's operating system and services generate security events and logs.
3. The victim's Wazuh Agent collects relevant events and forwards them to the Wazuh Server.
4. The local Wazuh Agent also collects selected security events from the Wazuh Server itself.
5. The Wazuh Manager analyses incoming events using its decoders and detection rules.
6. The Wazuh Indexer stores and indexes the resulting alerts.
7. The Wazuh Dashboard displays security events for investigation.
8. The Python AI module processes selected alerts, performs preprocessing and generates additional risk context and recommendations.
9. If implemented and tested, Wazuh Active Response may execute predefined actions against selected threats.

The AI module is intended to complement traditional SIEM detection mechanisms rather than replace them.

It must not be described as an operational AI detector until its data source, detection logic or machine-learning model, evaluation and results have been implemented and tested.

## 6. Security boundaries and operational precautions

- Keep attack simulations on the isolated `mini-soc-lab` network.
- Use only systems belonging to this laboratory or systems for which explicit authorisation has been obtained.
- Do not expose the victim's SSH or web services to the public Internet.
- Restrict dashboard access to trusted interfaces.
- Use dedicated test credentials.
- Never reuse personal passwords.
- Do not commit raw logs, credentials, tokens or unredacted alert exports to GitHub.
- Use sanitised sample data in the repository.
- Record actual VM addresses, interface names, software versions and test results after deployment.

## 7. Implementation checklist

- [ ] Verify KVM/libvirt and virt-manager on Fedora 44.
- [ ] Inspect the existing libvirt NAT network.
- [ ] Create the isolated `mini-soc-lab` network.
- [ ] Create the Kali Linux attacker VM.
- [ ] Create the Ubuntu Server Wazuh VM.
- [ ] Create the Ubuntu Server victim VM.
- [ ] Attach both network interfaces to each VM.
- [ ] Configure and verify static IP addresses.
- [ ] Confirm VM-to-VM connectivity.
- [ ] Install Wazuh central components on Ubuntu Server.
- [ ] Install and configure the local Wazuh Agent on the Wazuh Server VM.
- [ ] Install and enrol the Wazuh Agent on the victim VM.
- [ ] Verify that both agents appear as active in the Wazuh Dashboard.
- [ ] Generate controlled test events and verify alert generation.
- [ ] Implement and evaluate the Python AI analysis module.
- [ ] Configure and test Wazuh Active Response after validating detection.

## 8. Architecture diagram

See [`network-topology.jpng`](./network-topology.jpng) for the proposed network topology.
