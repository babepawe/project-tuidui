from collections import Counter
import csv
from pathlib import Path

BASE_DIR = Path("data/raw/tsl51")
META_DIR = BASE_DIR / "metadata"


def audit_csv(name, filename, path_col=None, id_col="video_id"):
  file_path = META_DIR / filename
  print(f"\n{'='*55}")
  print(f"ตรวจสอบไฟล์: {name} ({filename})")
  print(f"{'='*55}")

  with open(file_path, mode="r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    columns = reader.fieldnames or []
    rows = list(reader)

  print(f"จำนวนแถวทั้งหมด: {len(rows):,} แถว")
  print(f"คอลัมน์ทั้งหมด: {columns}")

  # 1. เช็กข้อมูลซ้ำ (Duplicates)
  seen_ids = set()
  dup_count = 0
  for row in rows:
    val = row.get(id_col, "")
    if val in seen_ids:
      dup_count += 1
    else:
      seen_ids.add(val)
  print(f"- จำนวน {id_col} ซ้ำ: {dup_count} รายการ")

  # 2. เช็กค่าว่าง (Missing values) ในแต่ละคอลัมน์
  null_counts = {
      col: sum(1 for r in rows if not r.get(col) or r.get(col).strip() == "")
      for col in columns
  }
  null_cols = {col: cnt for col, cnt in null_counts.items() if cnt > 0}
  if null_cols:
    print("- คอลัมน์ที่มีค่าว่าง (Null):")
    for col, cnt in null_cols.items():
      print(f"    * {col}: {cnt:,} แถว")
  else:
    print("- ไม่พบค่าว่างในตาราง")

  # 3. เช็กความสมบูรณ์ของไฟล์วิดีโอตาม video_path (ถ้ามี)
  if path_col and path_col in columns:
    missing_files = 0
    empty_files = 0
    for r in rows:
      rel_path = r.get(path_col, "").strip()
      if rel_path:
        full_path = BASE_DIR / rel_path
        if not full_path.exists():
          missing_files += 1
        elif full_path.stat().st_size == 0:
          empty_files += 1
    print(f"- ไฟล์วิดีโอตาม {path_col}:")
    print(f"    * หาไฟล์ไม่พบ (Missing): {missing_files} ไฟล์")
    print(f"    * ไฟล์เสียขนาด 0 bytes (Corrupted): {empty_files} ไฟล์")

  # 4. เช็กสถานะ extraction_status (ถ้ามี)
  if "extraction_status" in columns:
    status_counts = Counter(r.get("extraction_status", "N/A") for r in rows)
    print("- สถานะการสกัด Landmark:")
    for status, cnt in status_counts.items():
      print(f"    * {status}: {cnt:,} แถว")

  return rows


if __name__ == "__main__":
  expert_rows = audit_csv("Expert Sign", "expert_metadata.csv")
  user_sign_rows = audit_csv(
      "User Sign", "user_sign_metadata.csv", path_col="video_path"
  )
  sentence_rows = audit_csv(
      "User Sentence", "sentence_metadata.csv", path_col="video_path"
  )

  print(f"\n{'='*55}")
  print("ตัวอย่างข้อมูล 3 แถวแรกของ User Sign และ Sentence")
  print(f"{'='*55}")

  print("\n[user_sign_metadata.csv]")
  for r in user_sign_rows[:3]:
    print(
        f"  video_id={r.get('video_id')} | sign_id={r.get('sign_id')} |"
        f" sign_clean={r.get('sign_clean')} | video_path={r.get('video_path')}"
    )

  print("\n[sentence_metadata.csv]")
  for r in sentence_rows[:3]:
    print(
        f"  video_id={r.get('video_id')} | sentence_id={r.get('sentence_id')} |"
        f" sentence_clean={r.get('sentence_clean')} |"
        f" video_path={r.get('video_path')}"
    )