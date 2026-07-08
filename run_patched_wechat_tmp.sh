#!/usr/bin/env bash
set -euo pipefail

APPDIR="/tmp/wechat-antirevoke-work/squashfs-root"
LOG="/tmp/wechat-patched.log"

if [[ ! -x "${APPDIR}/AppRun" ]]; then
  echo "patched AppDir not found: ${APPDIR}" >&2
  exit 1
fi

case "${XMODIFIERS:-}" in
  "@im=ibus")
    : "${QT_IM_MODULE:=ibus}"
    ;;
  *)
    : "${QT_IM_MODULE:=fcitx}"
    ;;
esac
export QT_IM_MODULE

: "${QT_AUTO_SCREEN_SCALE_FACTOR:=1}"
export QT_AUTO_SCREEN_SCALE_FACTOR

if [[ "${1:-}" == "--log" ]]; then
  shift
  exec "${APPDIR}/AppRun" "$@" >"${LOG}" 2>&1
fi

exec "${APPDIR}/AppRun" "$@"
