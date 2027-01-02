#!/usr/bin/env bash
set -euo pipefail

REPO="${FLOPPYMONITOR_REPO:-gattomarcomix/FloppyCert}"
KEY_DIR="${FLOPPYMONITOR_KEY_DIR:-${HOME}/.local/share/floppymonitor-signing}"
KEYSTORE="$KEY_DIR/monitor.keystore"
ALIAS="androiddebugkey"
STOREPASS="android"
PIN_NAME="FLOPPYMONITOR_SIGNER_SHA256"
SECRET_NAME="FLOPPYMONITOR_DEBUG_KEYSTORE_B64"

command -v gh >/dev/null || { echo 'gh CLI required' >&2; exit 1; }
command -v keytool >/dev/null || { echo 'keytool required' >&2; exit 1; }
command -v openssl >/dev/null || { echo 'openssl required' >&2; exit 1; }
gh auth status >/dev/null
umask 077
mkdir -p "$KEY_DIR"
chmod 700 "$KEY_DIR"
if [[ -e "$KEYSTORE" ]]; then
  chmod 600 "$KEYSTORE"
  cp -p "$KEYSTORE" "$KEYSTORE.bak"
  chmod 600 "$KEYSTORE.bak"
fi

# Inspect both remote names before any creation or mutation.
secrets=$(gh secret list --repo "$REPO" --json name --jq '.[].name')
variables=$(gh variable list --repo "$REPO" --json name --jq '.[].name')
secret_exists=0; pin_exists=0
grep -Fxq "$SECRET_NAME" <<<"$secrets" && secret_exists=1 || true
grep -Fxq "$PIN_NAME" <<<"$variables" && pin_exists=1 || true

if [[ ! -e "$KEYSTORE" ]]; then
  if (( secret_exists || pin_exists )); then
    echo 'Remote signing configuration exists without the local keystore; refusing to generate or replace a key.' >&2
    exit 2
  fi
  tmp="$KEY_DIR/.monitor.keystore.$$"
  trap 'rm -f "$tmp"' EXIT
  keytool -genkeypair -noprompt -keystore "$tmp" -storepass "$STOREPASS" -keypass "$STOREPASS" -alias "$ALIAS" -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=FloppyMonitor,O=FloppyC' >/dev/null
  chmod 600 "$tmp"
  mv -n "$tmp" "$KEYSTORE"
  chmod 600 "$KEYSTORE"
fi

cert_file="$KEY_DIR/.cert.$$"
trap 'rm -f "$cert_file"' EXIT
keytool -exportcert -rfc -alias "$ALIAS" -keystore "$KEYSTORE" -storepass "$STOREPASS" 2>/dev/null | openssl x509 -outform DER > "$cert_file"
cert=$(sha256sum "$cert_file" | awk '{print $1}')
[[ "$cert" =~ ^[a-f0-9]{64}$ ]]

if (( pin_exists )); then
  remote_pin=$(gh variable get "$PIN_NAME" --repo "$REPO")
  [[ "$remote_pin" == "$cert" ]] || { echo 'Remote certificate pin differs from protected local keystore; refusing changes.' >&2; exit 3; }
else
  if (( secret_exists )); then
    echo 'Secret exists but certificate pin is missing; cannot prove the secret matches the local key. Manual recovery required.' >&2
    exit 4
  fi
  gh variable set "$PIN_NAME" --repo "$REPO" --body "$cert" >/dev/null
fi

if (( ! secret_exists )); then
  encoded=$(base64 < "$KEYSTORE" | tr -d '\n')
  printf '%s' "$encoded" | gh secret set "$SECRET_NAME" --repo "$REPO"
  unset encoded
fi

echo 'Persistent signing configuration is present; local keystore certificate matches the remote pin.'
echo 'GitHub does not expose secret values, so remote secret/key byte equality cannot be independently read back.'
echo "Local keystore retained at: $KEYSTORE"
