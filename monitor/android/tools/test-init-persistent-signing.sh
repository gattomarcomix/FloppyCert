#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/home" "$T/state"
export HOME="$T/home" FLOPPYMONITOR_KEY_DIR="$T/keys" FLOPPYMONITOR_REPO='owner/repo' GH_STATE="$T/state"
cat > "$T/bin/gh" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
cmd=$1; shift
case "$cmd" in
 auth) exit 0;;
 secret)
  sub=$1; shift
  if [[ $sub == list ]]; then [[ -f $GH_STATE/secret ]] && echo FLOPPYMONITOR_DEBUG_KEYSTORE_B64; exit 0; fi
  if [[ $sub == set ]]; then cat >/dev/null; touch "$GH_STATE/secret"; exit 0; fi;;
 variable)
  sub=$1; shift
  if [[ $sub == list ]]; then [[ -f $GH_STATE/pin ]] && echo FLOPPYMONITOR_SIGNER_SHA256; exit 0; fi
  if [[ $sub == set ]]; then while (($#)); do if [[ $1 == --body ]]; then shift; printf %s "$1" > "$GH_STATE/pin"; fi; shift; done; exit 0; fi
  if [[ $sub == get ]]; then cat "$GH_STATE/pin"; exit 0; fi;;
esac
exit 90
STUB
chmod +x "$T/bin/gh"; export PATH="$T/bin:$PATH"
bash "$ROOT/init-persistent-signing.sh" >/dev/null
test -f "$FLOPPYMONITOR_KEY_DIR/monitor.keystore"; test -f "$GH_STATE/pin"; test -f "$GH_STATE/secret"
test "$(stat -c %a "$FLOPPYMONITOR_KEY_DIR")" = 700
test "$(stat -c %a "$FLOPPYMONITOR_KEY_DIR/monitor.keystore")" = 600
sha1=$(sha256sum "$FLOPPYMONITOR_KEY_DIR/monitor.keystore" | cut -d' ' -f1)
bash "$ROOT/init-persistent-signing.sh" >/dev/null
sha2=$(sha256sum "$FLOPPYMONITOR_KEY_DIR/monitor.keystore" | cut -d' ' -f1); test "$sha1" = "$sha2"
rm "$GH_STATE/secret"; bash "$ROOT/init-persistent-signing.sh" >/dev/null; test -f "$GH_STATE/secret"
printf '%064d' 1 > "$GH_STATE/pin"; if bash "$ROOT/init-persistent-signing.sh" >/dev/null 2>&1; then exit 1; fi
rm -rf "$FLOPPYMONITOR_KEY_DIR"; rm -f "$GH_STATE/pin"; touch "$GH_STATE/secret"
if bash "$ROOT/init-persistent-signing.sh" >/dev/null 2>&1; then exit 1; fi
echo 'PASS: fresh init, idempotency, same-key partial resume, mismatch refusal, orphan-secret refusal, file permissions.'
