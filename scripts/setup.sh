install_custom_rules() {
  local source="${REPO_ROOT}/wazuh/rules/custom-rules.xml"
  local destination="${WAZUH_RULES_DIR}/custom-rules.xml"

  log "Installing custom rules..."

  if [[ ! -f "${source}" ]]; then
    err "Custom rules file not found: ${source}"
    exit 1
  fi

  if [[ -f "${destination}" ]]; then
    if cmp -s "${source}" "${destination}"; then
      log "Custom rules are already up to date."
      return
    fi

    local backup="${destination}.bak.$(date +%Y%m%d%H%M%S)"
    cp "${destination}" "${backup}"
    log "Previous custom rules backed up to ${backup}"
  fi

  install -o wazuh -g wazuh -m 660 "${source}" "${destination}"
  log "Custom rules installed to ${destination}"
}
