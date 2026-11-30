#!/bin/bash
# Render lại 7 video sa bàn 5 nút CÓ XE MÁY (16/11) từ kich_ban_*.json trong thư mục này.
# Mỗi video: Blender ra khung JPEG vào thư mục tạm → nhãn nhan_<tên>.json → mp4 trong _dau_vao_vision/ → xóa khung.
# Dùng: bash render_tat_ca.sh [tên ...]   (mặc định: train val xe_hong xe_hong_vuot che_camera nut_hong nut_khan)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
BL=/Applications/Blender.app/Contents/MacOS/Blender
TMP="${TMPDIR:-/tmp}/xe_may_khung"
NAMES=("$@"); [ ${#NAMES[@]} -eq 0 ] && NAMES=(train val xe_hong xe_hong_vuot che_camera nut_hong nut_khan)
mkdir -p "$HERE/_dau_vao_vision"
for n in "${NAMES[@]}"; do
  free_gb=$(df -g / | awk 'NR==2{print $4}')
  if [ "$free_gb" -lt 8 ]; then echo "DỪNG: đĩa còn ${free_gb} GB (< 8 GB)"; exit 2; fi
  echo "=== $n  $(date +%H:%M:%S)  đĩa trống ${free_gb} GB"
  rm -rf "$TMP/$n"; mkdir -p "$TMP/$n"
  extra=(); [ "$n" = train ] && extra=(--rois "$HERE/rois_video_5nut.json")
  (cd "$HERE/../blender" && "$BL" -b -P dung_video_5nut.py -- --scenario "$HERE/kich_ban_$n.json" \
      --frames-dir "$TMP/$n" --labels "$HERE/nhan_$n.json" ${extra[@]+"${extra[@]}"} 2>&1 | grep -E "^\[video\]|Traceback|Error:" | grep -v "Not freed")
  (cd "$HERE/../video_demo" && uv run -q --with opencv-python-headless --with numpy python video_ml.py encode \
      "$TMP/$n" "$HERE/_dau_vao_vision/video_$n.mp4" 10)
  rm -rf "$TMP/$n"
done
echo "XONG $(date +%H:%M:%S)"
