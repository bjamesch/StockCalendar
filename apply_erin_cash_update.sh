#!/bin/bash
# Apply Erin's 2026-08-09 NT$20,000 allowance and refresh the panel.
# Run on the Pi: bash ~/photopainter-calendar/apply_erin_cash_update.sh

set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"

cat > "$DIR/erin_savings.json" <<'EOF'
{"cash_nt": 22466, "tsmc_shares": 10}
EOF

cat > "$DIR/cash_history.json" <<'EOF'
{
  "changes": [
    {"date": "2026-07-26", "cash_nt": 2466, "delta_nt": 0},
    {"date": "2026-08-09", "cash_nt": 22466, "delta_nt": 20000}
  ]
}
EOF

chmod 600 "$DIR/erin_savings.json" "$DIR/cash_history.json"
/usr/bin/python3 "$DIR/dashboard.py" --force
echo "Done — panel refresh triggered."
