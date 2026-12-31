#!/bin/sh
# Làm việc với kho R2 (Cloudflare) bằng rclone. Dùng chung cho máy bạn và runner GitHub.
#
# Khoá: đọc từ biến môi trường R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET.
#   Trên runner: workflow truyền từ GitHub Secrets.
#   Trên máy: tự nạp file ~/.config/personal-social-content/r2.env nếu có (đổi đường dẫn bằng R2_ENV_FILE).
# Không dùng file cấu hình rclone, không in khoá ra màn hình.
#
# Dùng:
#   sh r2.sh check                      thử ghi, đọc lại, xoá một file nhỏ trong _canary/ (không đụng file khác)
#   sh r2.sh ls [tiền_tố]               liệt kê (mặc định cả bucket, theo thư mục)
#   sh r2.sh du [tiền_tố]               dung lượng
#   sh r2.sh push <thư_mục_máy> <tiền_tố>   tải lên (chỉ thêm và cập nhật, KHÔNG xoá gì trên R2)
#   sh r2.sh pull <tiền_tố> <thư_mục_máy>   tải về
#   sh r2.sh get <đường_dẫn_trên_R2> <file_máy>   tải về MỘT file
#   sh r2.sh put <file_máy> <đường_dẫn_trên_R2>   tải lên MỘT file
#   sh r2.sh files <tiền_tố>           liệt kê từng file trong tiền tố
#   sh r2.sh json <tiền_tố>            liệt kê từng file kèm dung lượng, dạng JSON
#   sh r2.sh fetch <tiền_tố> <danh_sách> <thư_mục_máy>   tải về đúng các file có tên trong danh sách
#   sh r2.sh link <đường_dẫn_trên_R2>    link xem tạm, sống 7 ngày (ai có link là xem được)
#   sh r2.sh plan <chuyến>             mở trang xem plan trên máy, và in link 7 ngày cho điện thoại
#   sh r2.sh bai <chuyến> <mã_bài>    tải ảnh đã dựng và chú thích của một bài về Downloads rồi mở ra xem
#   sh r2.sh video <chuyến> <mã>      tải video đã dựng và ảnh bìa về Downloads rồi mở ra xem
#   sh r2.sh exists <đường_dẫn_trên_R2>   mã 0 có, 1 không có, 2 lỗi
set -eu

ENV_FILE=${R2_ENV_FILE:-$HOME/.config/personal-social-content/r2.env}
if [ -z "${R2_ACCOUNT_ID:-}" ] && [ -f "$ENV_FILE" ]; then set -a; . "$ENV_FILE"; set +a; fi
for v in R2_ACCOUNT_ID R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY R2_BUCKET; do
  eval "val=\${$v:-}"
  [ -n "$val" ] || { echo "x  Thiếu biến $v (đặt trong môi trường hoặc trong $ENV_FILE)" >&2; exit 1; }
done
command -v rclone >/dev/null || { echo "x  Chưa có rclone (Mac: brew install rclone)" >&2; exit 1; }

# Cloudflare R2 là S3-compatible. Provider 'Cloudflare' có từ rclone khoảng 1.59 (chưa kiểm chứng chính xác); bản cũ hơn dùng 'Other'.
ver=$(rclone version | head -1 | sed -E 's/[^0-9]*([0-9]+\.[0-9]+).*/\1/')
if [ "$(printf '%s\n1.59\n' "$ver" | sort -t. -k1,1n -k2,2n | head -1)" = "1.59" ]; then PROVIDER=${R2_PROVIDER:-Cloudflare}; else PROVIDER=${R2_PROVIDER:-Other}; fi
export RCLONE_CONFIG_R2_TYPE=s3
export RCLONE_CONFIG_R2_PROVIDER=$PROVIDER
export RCLONE_CONFIG_R2_ACCESS_KEY_ID=$R2_ACCESS_KEY_ID
export RCLONE_CONFIG_R2_SECRET_ACCESS_KEY=$R2_SECRET_ACCESS_KEY
export RCLONE_CONFIG_R2_ENDPOINT="https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com"
export RCLONE_CONFIG_R2_REGION=auto
export RCLONE_CONFIG_R2_NO_CHECK_BUCKET=true   # token giới hạn một bucket không có quyền tạo bucket
B="r2:$R2_BUCKET"
RC_OPTS="--transfers 4 --checkers 8 --retries 2 --low-level-retries 5 --stats-one-line --stats 15s -v"

cmd=${1:-}; [ $# -eq 0 ] || shift
case "$cmd" in
  check)
    echo "== R2 check (bucket $R2_BUCKET, rclone $ver, provider $PROVIDER)"
    stamp=$(date +%s)-$$
    obj="_canary/$stamp.txt"
    tmp=$(mktemp)
    printf 'canary %s\n' "$stamp" > "$tmp"
    rclone copyto "$tmp" "$B/$obj"
    back=$(rclone cat "$B/$obj")
    rclone deletefile "$B/$obj"
    rm -f "$tmp"
    [ "$back" = "canary $stamp" ] || { echo "x  Nội dung đọc lại không khớp" >&2; exit 1; }
    echo "OK: ghi, đọc lại và xoá được"
    ;;
  ls)  rclone lsf --dirs-only "$B/${1:-}" ;;
  files) rclone lsf -R --files-only "$B/${1:?Dùng: r2.sh files <tiền_tố>}" ;;
  json)  rclone lsjson -R --files-only --no-mimetype "$B/${1:?Dùng: r2.sh json <tiền_tố>}" ;;
  fetch)
    [ $# -eq 3 ] || { echo "Dùng: r2.sh fetch <tiền_tố> <danh_sách> <thư_mục_máy>" >&2; exit 1; }
    # shellcheck disable=SC2086
    rclone copy $RC_OPTS --files-from-raw "$2" "$B/$1" "$3" ;;
  link)  rclone link --expire 168h "$B/${1:?Dùng: r2.sh link <đường_dẫn_trên_R2>}" ;;
  plan)
    f="${TMPDIR:-/tmp}/plan-${1:?Dùng: r2.sh plan <chuyến>}.html"
    rclone copyto "$B/out/$1/plan.html" "$f"
    echo "Link cho điện thoại (7 ngày, ai có link là xem được):"; rclone link --expire 168h "$B/out/$1/plan.html"
    if command -v open >/dev/null; then open "$f"; else echo "$f"; fi ;;
  bai)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh bai <chuyến> <mã_bài>" >&2; exit 1; }
    to="$HOME/Downloads/$2-$(date +%H%M%S)"; mkdir -p "$to"
    rclone copyto "$B/out/$1/$2.zip" "$to/bai.zip"; unzip -q "$to/bai.zip" -d "$to"; rm "$to/bai.zip"
    echo "Ảnh và chú thích: $to"
    echo "Link cho điện thoại (7 ngày, ai có link là xem được):"; rclone link --expire 168h "$B/out/$1/$2.html"
    if command -v open >/dev/null; then open "$to/xem.html"; fi ;;
  video)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh video <chuyến> <mã>" >&2; exit 1; }
    to="$HOME/Downloads/$2-$(date +%H%M%S)"; mkdir -p "$to"
    rclone copy --include "$2.mp4" --include "$2-bia-*.jpg" "$B/out/$1" "$to"
    [ -f "$to/$2.mp4" ] || { rmdir "$to" 2>/dev/null; echo "x  Chưa có video $2 trên R2" >&2; exit 1; }
    echo "Video và ảnh bìa: $to"
    echo "Link cho điện thoại (7 ngày, ai có link là xem được):"
    for f in "$to"/*; do rclone link --expire 168h "$B/out/$1/$(basename "$f")"; done
    if command -v open >/dev/null; then open "$to" "$to/$2.mp4"; fi ;;
  du)  rclone size "$B/${1:-}" ;;
  push)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh push <thư_mục_máy> <tiền_tố>" >&2; exit 1; }
    [ -d "$1" ] || { echo "x  Không có thư mục $1" >&2; exit 1; }
    # shellcheck disable=SC2086
    rclone copy $RC_OPTS "$1" "$B/$2" ;;
  pull)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh pull <tiền_tố> <thư_mục_máy>" >&2; exit 1; }
    # shellcheck disable=SC2086
    rclone copy $RC_OPTS "$B/$1" "$2" ;;
  exists)
    # mã 0 nếu có file, 1 nếu không có, 2 nếu lỗi mạng/khoá (để không nhầm "không có" với "không hỏi được")
    [ $# -eq 1 ] || { echo "Dùng: r2.sh exists <đường_dẫn_trên_R2>" >&2; exit 2; }
    d=$(dirname "$1"); f=$(basename "$1")
    out=$(rclone lsf --files-only --include "$f" "$B/$d" 2>/dev/null) || { rc=$?; [ "$rc" = 3 ] && exit 1; exit 2; }
    [ -n "$out" ] && exit 0 || exit 1 ;;
  get)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh get <đường_dẫn_trên_R2> <file_máy>" >&2; exit 1; }
    mkdir -p "$(dirname "$2")"
    # shellcheck disable=SC2086
    rclone copyto $RC_OPTS "$B/$1" "$2" ;;
  put)
    [ $# -eq 2 ] || { echo "Dùng: r2.sh put <file_máy> <đường_dẫn_trên_R2>" >&2; exit 1; }
    [ -f "$1" ] || { echo "x  Không có file $1" >&2; exit 1; }
    # shellcheck disable=SC2086
    rclone copyto $RC_OPTS "$1" "$B/$2" ;;
  *)
    sed -n '2,26p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
