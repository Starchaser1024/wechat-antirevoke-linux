#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PATCHER="${SCRIPT_DIR}/wechat_antirevoke_patch.py"
RUNNER="${SCRIPT_DIR}/run_patched_wechat_tmp.sh"
BINARY="/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat"

usage() {
  cat <<EOF
Usage: $(basename "$0") <command>

Commands:
  status    Show patch and backup status
  backup    Create original backup if missing
  patch     Backup and apply anti-revoke patch
  restore   Restore full original binary from backup
  run       Start patched WeChat test AppDir
  start     Patch, verify, then start WeChat
  verify    Verify current binary state

Default binary:
  ${BINARY}
EOF
}

need_file() {
  local path="$1"
  if [[ ! -f "${path}" ]]; then
    echo "missing file: ${path}" >&2
    exit 1
  fi
}

need_executable() {
  local path="$1"
  if [[ ! -x "${path}" ]]; then
    echo "missing executable: ${path}" >&2
    exit 1
  fi
}

patcher() {
  need_file "${PATCHER}"
  python3 "${PATCHER}" "$@" "${BINARY}"
}

command="${1:-}"
case "${command}" in
  status)
    patcher status
    ;;
  backup)
    patcher backup
    ;;
  patch|apply)
    patcher apply
    ;;
  restore)
    patcher restore
    ;;
  verify)
    patcher verify
    ;;
  run)
    need_executable "${RUNNER}"
    exec "${RUNNER}" "${@:2}"
    ;;
  start)
    patcher apply
    patcher verify
    need_executable "${RUNNER}"
    exec "${RUNNER}" "${@:2}"
    ;;
  ""|-h|--help|help)
    usage
    ;;
  *)
    echo "unknown command: ${command}" >&2
    usage >&2
    exit 2
    ;;
esac
