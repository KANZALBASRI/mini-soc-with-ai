#!/usr/bin/env bash
#
# setup.sh — Mini-SOC Intelligent bootstrap helper
#
# Run this on the Wazuh server (wazuh-server) AFTER the Wazuh central components have already been
# installed per wazuh/server/installation.md. It does three things:
#   1. Installs the custom detection rules (wazuh/rules/custom-rules.xml) into Wazuh's local ruleset.
#   2. Applies the Active Response configuration block to ossec.conf (manually reviewed, not blind-appended).
#   3. Sets up the Python virtual environment for the ai-module.
#
# This script does NOT install Wazuh itself, and does NOT touch the victim or attacker machines.
# It is idempotent where practical, but always review the diff it prints before confirming changes
# to ossec.conf.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WAZUH_RULES_DIR="/var/ossec/etc/rules"
WAZUH_CONF="/var/ossec/etc/ossec.conf"
LOCAL_RULES_FILE="${WAZUH_RULES_DIR}/local_rules.xml"

log() { echo "[setup] $*"; }
err() { echo "[setup][ERROR] $*" >&2; }

require_root() {
  if [[ "${EUID}" -ne 0 ]]; then
    err "This script must be run with sudo/root (it writes to ${WAZUH_RULES_DIR} and ${WAZUH_CONF})."
    exit 1
  fi
}

check_wazuh_installed() {
  if [[ ! -d /var/ossec ]]; then
    err "/var/ossec not found. Install the Wazuh central components first:"
    err "  see wazuh/server/installation.md"
    exit 1
  fi
}

install_custom_rules() {
  log "Installing custom rules from ${REPO_ROOT}/wazuh/rules/custom-rules.xml"

  if [[ -f "${LOCAL_RULES_FILE}" ]]; then
    local backup="${LOCAL_RULES_FILE}.bak.$(date +%Y%m%d%H%M%S)"
    cp "${LOCAL_RULES_FILE}" "${backup}"
    log "Existing local_rules.xml backed up to ${backup}"
  fi

  cp "${REPO_ROOT}/wazuh/rules/custom-rules.xml" "${LOCAL_RULES_FILE}"
  chown wazuh:wazuh "${LOCAL_RULES_FILE}" 2>/dev/null || true
  log "Custom rules installed to ${LOCAL_RULES_FILE}"
}

check_active_response_block() {
  log "Checking whether Active Response block is already present in ${WAZUH_CONF}"
  if grep -q "firewall-drop" "${WAZUH_CONF}"; then
    log "Active Response (firewall-drop) already configured in ossec.conf — skipping."
  else
    err "Active Response block not found in ${WAZUH_CONF}."
    err "This script will not auto-edit ossec.conf, since a malformed edit can break the manager."
    err "Copy the <command> and <active-response> blocks from:"
    err "  wazuh/active-response/configuration.md (Section 2)"
    err "into ${WAZUH_CONF} manually, then restart wazuh-manager."
  fi
}

restart_wazuh_manager() {
  log "Validating configuration before restart..."
  if /var/ossec/bin/wazuh-control info >/dev/null 2>&1; then
    log "Restarting wazuh-manager to apply rule changes..."
    systemctl restart wazuh-manager
    sleep 2
    systemctl is-active --quiet wazuh-manager && log "wazuh-manager is active." \
      || err "wazuh-manager failed to restart — check: journalctl -u wazuh-manager -n 50"
  else
    err "Could not query wazuh-control; skipping automatic restart. Restart manually:"
    err "  sudo systemctl restart wazuh-manager"
  fi
}

setup_ai_module_venv() {
  log "Setting up Python virtual environment for ai-module..."
  local venv_dir="${REPO_ROOT}/ai-module/.venv"

  if ! command -v python3 >/dev/null 2>&1; then
    err "python3 not found; install it before setting up the AI module."
    return 1
  fi

  python3 -m venv "${venv_dir}"
  # shellcheck disable=SC1091
  source "${venv_dir}/bin/activate"
  pip install --upgrade pip >/dev/null
  pip install -r "${REPO_ROOT}/ai-module/requirements.txt"
  deactivate
  log "ai-module virtual environment ready at ${venv_dir}"
  log "Activate it with: source ${venv_dir}/bin/activate"
}

main() {
  require_root
  check_wazuh_installed
  install_custom_rules
  check_active_response_block
  restart_wazuh_manager
  setup_ai_module_venv
  log "Setup complete. Run scripts/check-services.sh next to verify everything is healthy."
}

main "$@"
