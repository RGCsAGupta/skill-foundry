#!/usr/bin/env bash
# Brand Namer — RDAP + WHOIS Domain Availability Checker
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: check-domains.sh <name> [tlds]
Example: check-domains.sh acme "com io co ai app dev org"

Queries DNS (dig), ICANN RDAP (https://rdap.org/domain/<domain>), and WHOIS
to distinguish unregistered domains from parked domains with empty DNS.
EOF
}

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] || [ $# -lt 1 ]; then
  usage
  exit $([ $# -lt 1 ] && [ "${1:-}" != "-h" ] && [ "${1:-}" != "--help" ] && echo 1 || echo 0)
fi

NAME="$1"
TLDS="${2:-com io co ai app dev org net}"

if ! [[ "$NAME" =~ ^[a-zA-Z0-9-]+$ ]]; then
  echo "Error: invalid domain label '$NAME' (use alphanumeric and hyphens only)." >&2
  exit 1
fi

echo "=== Domain Availability Report: $NAME ==="
echo "Checked: $(date -u '+%Y-%m-%d %H:%M UTC')"
echo ""

for tld in $TLDS; do
  domain="${NAME}.${tld}"
  dns=""
  if command -v dig >/dev/null 2>&1; then
    dns="$(dig +short "$domain" A 2>/dev/null || true)"
  fi

  rdap_code="000"
  if command -v curl >/dev/null 2>&1; then
    rdap_code="$(curl -sSL -o /dev/null -w "%{http_code}" --max-time 6 "https://rdap.org/domain/${domain}" 2>/dev/null || echo "000")"
  fi

  whois_result=""
  if [ "$rdap_code" != "200" ] && command -v whois >/dev/null 2>&1; then
    whois_result="$(whois "$domain" 2>/dev/null || true)"
  fi

  if [ "$rdap_code" = "404" ] && echo "$whois_result" | grep -qiE "no match|not found|domain not found|no data found|no entries found"; then
    status="LIKELY AVAILABLE (RDAP 404 + WHOIS no-match)"
  elif [ "$rdap_code" = "404" ] && [ -z "$whois_result" ]; then
    status="LIKELY AVAILABLE (RDAP 404; verify registrar)"
  elif echo "$whois_result" | grep -qiE "no match|not found|domain not found|no data found|no entries found"; then
    status="LIKELY AVAILABLE (WHOIS no-match)"
  elif [ -z "$dns" ]; then
    status="REGISTERED / PARKED (no DNS A-record; RDAP HTTP ${rdap_code})"
  else
    status="ACTIVE (has DNS; RDAP HTTP ${rdap_code})"
  fi

  printf "%-25s %s\n" "$domain" "$status"
done
