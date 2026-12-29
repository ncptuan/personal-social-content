#!/bin/sh
# Cài thứ cần cho máy GitHub (Linux). Trên Mac không cài gì, chỉ báo nếu thiếu.
# Dùng: sh setup-env.sh [claude] [rclone] [ffmpeg]     (không tham số = tất cả)
#   ffmpeg  để trích khung hình từ clip
#   claude  thứ mà lệnh của Claude Code cần để chạy trong hộp cát
#   rclone  để nói chuyện với R2
# Thư viện ảnh của Python không cài ở đây: các script trong tools/photo tự khai báo, `uv run --script` tự lo.
set -eu
OS=$(uname -s)
SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
log()  { printf '== %s\n' "$*"; }
warn() { printf '!  %s\n' "$*"; }
die()  { printf 'x  %s\n' "$*" >&2; exit 1; }
[ "$OS" != Linux ] || $SUDO apt-get update -qq

step_claude() {
  log "claude (hộp cát cho lệnh)"
  if [ "$OS" != Linux ]; then warn "Không phải Linux, bỏ qua."; return 0; fi
  $SUDO apt-get install -y -qq bubblewrap socat >/dev/null
  # Ubuntu có thể cấm hộp cát với chương trình lạ. Máy này bị xoá sau khi chạy.
  bwrap --ro-bind / / --unshare-user --unshare-pid --unshare-net true 2>/dev/null || $SUDO sysctl -q -w kernel.apparmor_restrict_unprivileged_userns=0
  bwrap --ro-bind / / --unshare-user --unshare-pid --unshare-net true && echo "hộp cát chạy được"
}

step_rclone() {
  log "rclone"
  command -v rclone >/dev/null && { rclone version | head -1; return 0; }
  if [ "$OS" = Linux ]; then $SUDO apt-get install -y -qq rclone; else warn "Chưa có rclone (brew install rclone)."; fi
}

step_ffmpeg() {
  log "ffmpeg"
  command -v ffmpeg >/dev/null && { ffmpeg -version | head -1; return 0; }
  if [ "$OS" = Linux ]; then $SUDO apt-get install -y -qq ffmpeg >/dev/null; ffmpeg -version | head -1; else warn "Chưa có ffmpeg (brew install ffmpeg)."; fi
}

[ $# -gt 0 ] || set -- claude rclone ffmpeg
for s in "$@"; do
  case "$s" in claude|rclone|ffmpeg) "step_$s" ;; *) die "Bước không có: $s (claude rclone ffmpeg)" ;; esac
done
