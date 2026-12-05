#!/bin/sh
# Install this mpv configuration, then fetch mpvacious.
#
#   sh mpv/install.sh                       # -> ~/.config/mpv
#   MPV_HOME=/some/dir sh mpv/install.sh
#
# Third-party code is fetched rather than vendored, so it keeps its own licence
# and this repo carries none:
#
#   mpvacious  Ajatt-Tools/mpvacious    v26.7.28.0       GPL-3.0
#
# mpvacious is pinned to the release this config was checked against: its
# subs2srs.conf keys and key bindings change between releases.
set -eu
MPVACIOUS_VERSION=v26.7.28.0
HERE=$(cd "$(dirname "$0")" && pwd)
DEST=${MPV_HOME:-$HOME/.config/mpv}

mkdir -p "$DEST/scripts" "$DEST/script-opts"
cp "$HERE/mpv.conf" "$DEST/"
cp "$HERE/script-opts/"* "$DEST/script-opts/"

echo "fetching mpvacious $MPVACIOUS_VERSION"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -sSL -o "$TMP/mpvacious.zip" "https://github.com/Ajatt-Tools/mpvacious/releases/download/$MPVACIOUS_VERSION/mpvacious_$MPVACIOUS_VERSION.zip"
rm -rf "$DEST/scripts/mpvacious"
unzip -qo "$TMP/mpvacious.zip" -d "$DEST/scripts"   # ships scripts/mpvacious/

echo "done -> $DEST"
