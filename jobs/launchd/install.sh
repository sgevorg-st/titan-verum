#!/usr/bin/env bash
# Installs / removes titan-verum's launchd agents (they survive logouts and reboots).
#   jobs/launchd/install.sh install   site|morning-check|slack-monitor|slack-pulse|email-monitor|github-digest|tech-map-hot|tech-map-daily|tech-map-weekly|all
#   jobs/launchd/install.sh uninstall <same>
#   jobs/launchd/install.sh status
# "all" installs site, morning-check, slack-monitor and slack-pulse. github-digest is installed when named. email-monitor is only installed when named
# explicitly, after you approve connecting email (it also needs ~/.titan-verum/state/email.enabled).
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
AGENTS="$HOME/Library/LaunchAgents"
UIDN="$(id -u)"
PY="$(command -v python3)"
PORT="$(python3 "$ROOT/jobs/lib/me.py" get site_port)"; PORT="${PORT:-8765}"
cmd="${1:-status}"; which="${2:-all}"
names() { [ "$which" = all ] && echo "site morning-check slack-monitor slack-pulse" || echo "$which"; }
mkdir -p "$AGENTS" "$HOME/.titan-verum/logs"
case "$cmd" in
  install)
    for n in $(names); do
      src="$HERE/com.titan-verum.$n.plist"; dst="$AGENTS/com.titan-verum.$n.plist"
      [ -f "$src" ] || { echo "no such job: $n" >&2; exit 2; }
      sed -e "s#__ROOT__#$ROOT#g" -e "s#__HOME__#$HOME#g" -e "s#__PYTHON__#$PY#g" -e "s#__PORT__#$PORT#g" "$src" > "$dst"
      plutil -lint "$dst" >/dev/null
      launchctl bootout "gui/$UIDN/com.titan-verum.$n" 2>/dev/null || true
      launchctl bootstrap "gui/$UIDN" "$dst"
      echo "installed com.titan-verum.$n"
    done ;;
  uninstall)
    for n in $(names); do
      launchctl bootout "gui/$UIDN/com.titan-verum.$n" 2>/dev/null || true
      rm -f "$AGENTS/com.titan-verum.$n.plist"; echo "removed com.titan-verum.$n"
    done ;;
  status) launchctl list | grep -E "PID|com.titan-verum" || echo "no titan-verum agents loaded" ;;
  *) echo "usage: install.sh install|uninstall|status [job|all]" >&2; exit 2 ;;
esac
