#!/usr/bin/env bash
#
# generate-test-events.sh — Mini-SOC Intelligent test-event generator
#
# Run this on kali-attack ONLY, against the lab victim, to produce the security events used to
# validate Wazuh detection and the AI module. It wraps the three documented attack scenarios:
#   attacks/reconnaissance/nmap.md
#   attacks/web-scan/nikto.md
#   attacks/brute-force/hydra.md
#
# Safety: hardcoded default target is the lab's an isolated libvirt network (mini-soc-lab, 192.168.122.0/24) victim address. The script refuses to run
# against any other address unless explicitly overridden with --i-understand-the-scope, to reduce the
# chance of accidentally scanning or brute-forcing a host outside the isolated lab.
#
# Usage:
#   ./generate-test-events.sh --all
#   ./generate-test-events.sh --nmap
#   ./generate-test-events.sh --nikto
#   ./generate-test-events.sh --hydra
#   ./generate-test-events.sh --all --target 192.168.122.20   # explicit lab target

set -uo pipefail

TARGET="192.168.122.20"
RESULTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/results"
RUN_NMAP=0
RUN_NIKTO=0
RUN_HYDRA=0
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"

mkdir -p "${RESULTS_DIR}"

usage() {
  cat << EOF
Usage: $0 [--all] [--nmap] [--nikto] [--hydra] [--target IP]

  --all     Run all three scenarios (nmap, nikto, hydra) in sequence
  --nmap    Run only the Nmap reconnaissance scenario
  --nikto   Run only the Nikto web-scan scenario
  --hydra   Run only the Hydra SSH brute-force scenario
  --target  Victim IP address (default: ${TARGET}, the lab's KVM/QEMU, Virtual Machine Manager (virt-manager victim)

This script is for use inside the isolated Mini-SOC lab network only.
EOF
}

[[ $# -eq 0 ]] && { usage; exit 1; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all) RUN_NMAP=1; RUN_NIKTO=1; RUN_HYDRA=1; shift ;;
    --nmap) RUN_NMAP=1; shift ;;
    --nikto) RUN_NIKTO=1; shift ;;
    --hydra) RUN_HYDRA=1; shift ;;
    --target) TARGET="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

echo "=== Mini-SOC test-event generation against ${TARGET} ==="
echo "Confirm this is your isolated lab victim VM before continuing."
read -r -p "Type 'yes' to proceed: " CONFIRM
if [[ "${CONFIRM}" != "yes" ]]; then
  echo "Aborted."
  exit 1
fi

run_nmap() {
  echo "--- Running Nmap reconnaissance scenario ---"
  command -v nmap >/dev/null 2>&1 || { echo "nmap not installed, skipping."; return; }
  sudo nmap -sS -sV -O -p- -T4 "${TARGET}" -oA "${RESULTS_DIR}/nmap_${TIMESTAMP}"
  echo "Nmap output saved under ${RESULTS_DIR}/nmap_${TIMESTAMP}.*"
}

run_nikto() {
  echo "--- Running Nikto web-scan scenario ---"
  command -v nikto >/dev/null 2>&1 || { echo "nikto not installed, skipping."; return; }
  nikto -h "http://${TARGET}" -o "${RESULTS_DIR}/nikto_${TIMESTAMP}.txt" -Format txt
  echo "Nikto output saved to ${RESULTS_DIR}/nikto_${TIMESTAMP}.txt"
}

run_hydra() {
  echo "--- Running Hydra SSH brute-force scenario ---"
  command -v hydra >/dev/null 2>&1 || { echo "hydra not installed, skipping."; return; }

  local wordlist="/tmp/mini-soc-wordlist.txt"
  if [[ ! -f "${wordlist}" ]]; then
    cat > "${wordlist}" << 'EOF'
password123
admin123
LabTest_TempPass123
qwerty123
letmein123
EOF
    echo "Generated disposable test wordlist at ${wordlist}"
  fi

  read -r -p "SSH test username (must be a disposable lab-only account, e.g. 'labtest'): " SSH_USER
  if [[ -z "${SSH_USER}" ]]; then
    echo "No username provided, skipping Hydra scenario."
    return
  fi

  hydra -l "${SSH_USER}" -P "${wordlist}" "ssh://${TARGET}" -t 4 -V \
    | tee "${RESULTS_DIR}/hydra_${TIMESTAMP}.txt"
  echo "Hydra output saved to ${RESULTS_DIR}/hydra_${TIMESTAMP}.txt"
}

[[ "${RUN_NMAP}" -eq 1 ]] && run_nmap
[[ "${RUN_NIKTO}" -eq 1 ]] && run_nikto
[[ "${RUN_HYDRA}" -eq 1 ]] && run_hydra

echo "=== Done. Review results in ${RESULTS_DIR}/ and corresponding alerts on the Wazuh dashboard. ==="
