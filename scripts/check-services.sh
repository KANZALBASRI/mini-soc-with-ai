#!/usr/bin/env bash
#
# check-services.sh — Mini-SOC Intelligent health check
#
# Run on wazuh-server to check the central components, or on victime with
# --role victim to check the agent and monitored services. Prints a plain-text
# summary; does not modify anything.
#
# Usage:
#   sudo ./check-services.sh                # defaults to --role server
#   sudo ./check-services.sh --role victim
#   sudo ./check-services.sh --role server --wazuh-ip 192.168.122.10
#   sudo ./check-services.sh --role victim --victim-ip 192.168.122.20

set -uo pipefail

ROLE="server"
WAZUH_IP="192.168.122.10"
VICTIM_IP="192.168.122.20"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --role) ROLE="$2"; shift 2 ;;
    --wazuh-ip) WAZUH_IP="$2"; shift 2 ;;
    --victim-ip) VICTIM_IP="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

PASS=0
FAIL=0

check_service() {
  local name="$1"
  if systemctl is-active --quiet "${name}"; then
    echo "  [OK]   ${name} is active"
    ((PASS++))
  else
    echo "  [FAIL] ${name} is NOT active"
    ((FAIL++))
  fi
}

check_port() {
  local port="$1" desc="$2"
  if ss -tulpn 2>/dev/null | grep -q ":${port}\b"; then
    echo "  [OK]   port ${port} (${desc}) is listening"
    ((PASS++))
  else
    echo "  [FAIL] port ${port} (${desc}) is NOT listening"
    ((FAIL++))
  fi
}

check_ping() {
  local ip="$1" desc="$2"
  if ping -c 2 -W 2 "${ip}" >/dev/null 2>&1; then
    echo "  [OK]   ${desc} (${ip}) is reachable"
    ((PASS++))
  else
    echo "  [FAIL] ${desc} (${ip}) is NOT reachable"
    ((FAIL++))
  fi
}

echo "=== Mini-SOC Intelligent — Service Check (role: ${ROLE}) ==="
echo

if [[ "${ROLE}" == "server" ]]; then
  echo "-- Wazuh central components --"
  check_service wazuh-manager
  check_service wazuh-indexer
  check_service wazuh-dashboard
  echo
  echo "-- Network ports --"
  check_port 443 "Wazuh dashboard HTTPS"
  check_port 1514 "agent communication"
  check_port 1515 "agent enrollment"
  check_port 55000 "Wazuh server API"
  echo
  echo "-- Agent connectivity --"
  if command -v /var/ossec/bin/agent_control >/dev/null 2>&1; then
    /var/ossec/bin/agent_control -l 2>/dev/null | sed 's/^/  /'
  else
    echo "  [INFO] agent_control not found; is /var/ossec in PATH? Skipping agent listing."
  fi

elif [[ "${ROLE}" == "victim" ]]; then
  echo "-- Wazuh agent --"
  check_service wazuh-agent
  echo
  echo "-- Monitored services --"
  check_service ssh
  if systemctl list-unit-files | grep -q '^apache2\.service'; then
    check_service apache2
  else
    echo "  [INFO] apache2 not installed — Nikto scenario prerequisite not met (see attacks/web-scan/nikto.md)"
  fi
  echo
  echo "-- Connectivity to Wazuh server --"
  check_ping "${WAZUH_IP}" "wazuh-server"
  echo
  echo "-- Firewall --"
  if command -v ufw >/dev/null 2>&1; then
    ufw status | sed 's/^/  /'
  else
    echo "  [INFO] ufw not installed"
  fi

else
  echo "Unknown --role '${ROLE}'. Use 'server' or 'victim'." >&2
  exit 1
fi

echo
echo "=== Summary: ${PASS} passed, ${FAIL} failed ==="
[[ "${FAIL}" -eq 0 ]] && exit 0 || exit 1
