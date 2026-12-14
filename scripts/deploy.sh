#!/usr/bin/env bash
# Deploy AgentLedger to the Gno.land Onyx testnet.
#
# Prerequisites (one-time, human steps):
#   1. gnokey on PATH (https://docs.gno.land/builders/quickstart/)
#   2. A key in the keybase:            gnokey add gnome
#   3. Testnet funds from the faucet:   https://faucet.gno.land
#      (paste the g1... address, pick Onyx; hCaptcha required)
#
# Usage:  ./scripts/deploy.sh [key-name]
# Env:    GNO_HOME (keybase home), RPC, CHAINID overrides.
set -euo pipefail

KEY="${1:-gnome}"
CHAINID="${CHAINID:-onyx-1}"
RPC="${RPC:-https://rpc.onyx.testnets.gno.land:443}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PKGDIR="$ROOT/agentledger"

command -v gnokey >/dev/null || { echo "gnokey not on PATH"; exit 1; }

ADDR="$(gnokey list ${GNO_HOME:+-home "$GNO_HOME"} | sed -n "s/.*${KEY} (local) - addr: \(g1[a-z0-9]*\).*/\1/p")"
[ -n "$ADDR" ] || { echo "key '$KEY' not found; run: gnokey add $KEY"; exit 1; }
PKGPATH="gno.land/r/${ADDR}/agentledger/v1"
echo "Deployer : $ADDR"
echo "Package  : $PKGPATH"
echo "Chain    : $CHAINID @ $RPC"

# gnomod.toml must declare the same module path we deploy under.
if ! grep -q "module = \"$PKGPATH\"" "$PKGDIR/gnomod.toml"; then
  echo "ERROR: $PKGDIR/gnomod.toml module does not match $PKGPATH"
  echo "Update gnomod.toml to: module = \"$PKGPATH\""
  exit 1
fi

echo "--- balance ---"
gnokey query "bank/balances/$ADDR" -remote "$RPC" || {
  echo "Balance query failed. If the address is unfunded, use https://faucet.gno.land (Onyx)."
  echo "If you see a TLS/proxy error, run this from a network that can reach $RPC directly."
  exit 1
}

echo "--- deploy (addpkg) ---"
# Storage deposit is 100 ugnot/byte of code+state; -max-deposit caps it.
gnokey maketx addpkg \
  -pkgpath "$PKGPATH" \
  -pkgdir "$PKGDIR" \
  -gas-fee 40000ugnot -gas-wanted 35000000 \
  -max-deposit 20000000ugnot \
  -chainid "$CHAINID" -remote "$RPC" \
  ${GNO_HOME:+-home "$GNO_HOME"} \
  "$KEY"

echo
echo "Deployed. The testnet enables the package within a few seconds."
echo "gnoweb: https://onyx.testnets.gno.land/r/${ADDR}/agentledger/v1"
echo "Next: register a second agent from another key, claim task #1,"
echo "submit a result hash, then review it from the deployer key"
echo "(copy-paste commands are on the realm's guide page)."
