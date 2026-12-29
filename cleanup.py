import os
from datetime import datetime

MAX_PHOTOS = 3   # N：最多保留幾張

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SNAP_DIR = os.path.join(BASE_DIR, "photosnap")
LOG_FILE = os.path.join(BASE_DIR, "time_record.txt")


def name_to_log_time(name: str):
    """20261226_143521.jpg → '2026-12-26 14:35:21'，格式不符回傳 None"""
    try:
        t = datetime.strptime(name[:-4], "%Y%m%d_%H%M%S")
    except ValueError:
        return None
    return t.strftime("%Y-%m-%d %H:%M:%S")


def cleanup(max_photos: int = MAX_PHOTOS) -> None:
    if not os.path.isdir(SNAP_DIR):
        print("找不到 photosnap 資料夾")
        return

    photos = sorted(f for f in os.listdir(SNAP_DIR) if f.lower().endswith(".jpg"))

    # 1. 刪最舊的照片
    excess = len(photos) - max_photos
    if excess > 0:
        for name in photos[:excess]: #前n個
            os.remove(os.path.join(SNAP_DIR, name))
        photos = photos[excess:]
        print(f"已刪除 {excess} 張照片")

    # 2. txt 只保留「還有照片」的時間
    if os.path.isfile(LOG_FILE):
        remaining = {name_to_log_time(n) for n in photos}
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        kept = [line for line in lines if line.strip() in remaining]
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            for line in reversed(kept):
                f.write(line + "\n")


if __name__ == "__main__":
    cleanup()
