from collections import defaultdict
import csv
from pathlib import Path
import random

BASE_DIR = Path("data/raw/tsl51")
META_DIR = BASE_DIR / "metadata"
ANN_DIR = Path("data/annotations")
SPLIT_DIR = Path("data/splits")

ANN_DIR.mkdir(parents=True, exist_ok=True)
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

# พจนานุกรมคำศัพท์ 52 คลาส (ไทย -> อังกฤษ)
SIGN_DICT_EN = {
    "แม่_var_1": ("แม่", "Mother"),
    "คุณ_var_1": ("คุณ", "You"),
    "แฟน_var_1": ("แฟน", "Boyfriend / Girlfriend"),
    "พี่_var_1": ("พี่", "Older sibling"),
    "น้อง_var_1": ("น้อง", "Younger sibling"),
    "ฉัน_var_2": ("ฉัน (สนิท)", "I / Me (informal)"),
    "ฉัน_var_1": ("ฉัน", "I / Me"),
    "ยาย_var_1": ("ยาย", "Grandmother"),
    "แมว_var_1": ("แมว", "Cat"),
    "ภาษามือ_var_1": ("ภาษามือ", "Sign language"),
    "ขนมปัง_var_1": ("ขนมปัง", "Bread"),
    "ข้าว_var_1": ("ข้าว", "Rice / Meal"),
    "ไข่_var_2": ("ไข่", "Egg"),
    "ถาม_ทำท่ามือถามไปยังผู้นั้น": ("ถาม", "Ask"),
    "เรียก_var_1": ("เรียก", "Call"),
    "ชอบ_var_1": ("ชอบ", "Like"),
    "เที่ยว_var_1": ("เที่ยว", "Travel / Hang out"),
    "ไป_var_2": ("ไป", "Go"),
    "เหงา_var_1": ("เหงา", "Lonely"),
    "แต่งงาน_var_1": ("แต่งงาน", "Marry"),
    "ร้อน_สองมือ": ("ร้อน", "Hot"),
    "โสด_var_1": ("โสด", "Single"),
    "โกรธ_var_1": ("โกรธ", "Angry"),
    "กลัว_var_1": ("กลัว", "Scared / Afraid"),
    "เหนื่อย_var_1": ("เหนื่อย", "Tired"),
    "สบายดี_var_1": ("สบายดี", "Fine / Well"),
    "ทำงาน_var_2": ("ทำงาน", "Work"),
    "เกิด_var_2": ("เกิด", "Born"),
    "ง่วง_var_1": ("ง่วง", "Sleepy"),
    "อยู่บ้าน_var_1": ("อยู่บ้าน", "Stay home"),
    "กิน_var_1": ("กิน", "Eat"),
    "เรียน_var_1": ("เรียน", "Study / Learn"),
    "ชื่อ_var_1": ("ชื่อ", "Name"),
    "ดี_var_1": ("ดี", "Good"),
    "ด้วยกัน_var_1": ("ด้วยกัน", "Together"),
    "หูหนวก_var_2": ("หูหนวก", "Deaf"),
    "สวัสดี_อายุเท่ากันหรือน้อยกว่า": ("สวัสดี", "Hello / Hi"),
    "ขอโทษ_อายุเท่ากันหรือน้อยกว่า": ("ขอโทษ", "Sorry"),
    "ขอบคุณ_เปิดมือสองข้าง": ("ขอบคุณ", "Thank you"),
    "วันนี้_var_1": ("วันนี้", "Today"),
    "เช้า_var_1": ("เช้า", "Morning"),
    "วันหยุด_var_1": ("วันหยุด", "Holiday / Weekend"),
    "พรุ่งนี้_var_1": ("พรุ่งนี้", "Tomorrow"),
    "อย่า_var_1": ("อย่า", "Don't"),
    "ทำไม_var_1": ("ทำไม", "Why"),
    "อะไร_var_1": ("อะไร", "What"),
    "ที่ไหน_var_1": ("ที่ไหน", "Where"),
    "กรุงเทพ_var_1": ("กรุงเทพ", "Bangkok"),
    "โรงเรียน_var_1": ("โรงเรียน", "School"),
    "บ้าน_var_1": ("บ้าน", "Home / House"),
    "ตลาด_var_4": ("ตลาด", "Market"),
    "null_act": ("ไม่มีท่าทาง", "No sign (Rest / Transition)"),
}


def gloss_to_english(gloss_seq):
  """แปลงลำดับ Gloss ภาษามือไทย (เช่น 'กรุงเทพ ฉัน เที่ยว ชอบ') เป็นประโยคภาษาอังกฤษ"""
  tokens = gloss_seq.strip().split()
  if not tokens:
    return ""

  pronoun_map = {
      "ฉัน": "I",
      "คุณ": "You",
      "แม่": "Mother",
      "ยาย": "Grandmother",
      "พี่": "Older sibling",
      "น้อง": "Younger sibling",
      "แฟน": "My partner",
      "แมว": "The cat",
  }

  if (
      len(tokens) == 4
      and tokens[0] == "กรุงเทพ"
      and tokens[2] == "เที่ยว"
      and tokens[3] == "ชอบ"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    verb = "like" if subj in ["I", "You"] else "likes"
    return f"{subj} {verb} traveling to Bangkok."

  if (
      len(tokens) == 3
      and tokens[0] == "ขนมปัง"
      and tokens[2] == "กิน"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    verb = "eat" if subj in ["I", "You"] else "eats"
    return f"{subj} {verb} bread."

  if (
      len(tokens) == 4
      and tokens[0] == "ไข่"
      and tokens[2] == "กิน"
      and tokens[3] == "ชอบ"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    verb = "like" if subj in ["I", "You"] else "likes"
    return f"{subj} {verb} eating eggs."

  if len(tokens) == 3 and tokens[1] == "เกิด" and tokens[2] == "หูหนวก":
    subj = pronoun_map.get(tokens[0], tokens[0])
    be = "was" if subj != "You" else "were"
    return f"{subj} {be} born deaf."

  if (
      len(tokens) == 3
      and tokens[0] == "ภาษามือ"
      and tokens[2] == "เรียน"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    verb = "learn" if subj in ["I", "You"] else "learns"
    return f"{subj} {verb} sign language."

  if (
      len(tokens) == 4
      and tokens[0] == "ภาษามือ"
      and tokens[2] == "เรียน"
      and tokens[3] == "ชอบ"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    verb = "like" if subj in ["I", "You"] else "likes"
    return f"{subj} {verb} learning sign language."

  if len(tokens) == 3 and tokens[1] == "ข้าว" and tokens[2] == "กิน":
    subj = pronoun_map.get(tokens[0], tokens[0])
    verb = "eat" if subj in ["I", "You"] else "eats"
    return f"{subj} {verb} rice."

  if (
      len(tokens) == 3
      and tokens[0] in ["สวัสดี", "ขอบคุณ"]
      and tokens[2] == "สบายดี"
  ):
    greet = "Hello," if tokens[0] == "สวัสดี" else "Thank you,"
    subj = pronoun_map.get(tokens[1], tokens[1])
    be = "am" if subj == "I" else ("are" if subj == "You" else "is")
    return f"{greet} {subj} {be} fine."

  if len(tokens) == 3 and tokens[0] == "คุณ" and tokens[1] == "ฉัน":
    if tokens[2] == "แต่งงาน":
      return "Will you marry me? / You marry me."
    if tokens[2] == "แฟน":
      return "Are you my partner? / You are my partner."

  if (
      len(tokens) == 3
      and tokens[0] == "ขอโทษ"
      and tokens[2] == "หูหนวก"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    be = "am" if subj == "I" else ("are" if subj == "You" else "is")
    return f"Sorry, {subj} {be} deaf."

  if (
      len(tokens) == 5
      and tokens[0] == "ขอโทษ"
      and tokens[2] == "ข้าว"
      and tokens[3] == "กิน"
      and tokens[4] == "ไป"
  ):
    subj = pronoun_map.get(tokens[1], tokens[1])
    return f"Excuse me, {subj} am going to eat."

  if gloss_seq == "พรุ่งนี้ คุณ ข้าว กิน ไป ที่ไหน":
    return "Where are you going to eat tomorrow?"
  if gloss_seq == "คุณ ชื่อ อะไร":
    return "What is your name?"
  if gloss_seq == "คุณ เกิด ที่ไหน":
    return "Where were you born?"

  word_map = {
      sign_id.split("_")[0]: en for sign_id, (_, en) in SIGN_DICT_EN.items()
  }
  return " ".join(word_map.get(t, t) for t in tokens)


def write_csv(path, fieldnames, rows):
  with open(path, mode="w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)


def main():
  random.seed(42)

  # 1. สร้างไฟล์ Label 52 คลาส (data/annotations/sign_labels.csv)
  sorted_signs = sorted(SIGN_DICT_EN.keys())
  sign_to_idx = {s: idx for idx, s in enumerate(sorted_signs)}

  label_rows = []
  for sign_id in sorted_signs:
    th, en = SIGN_DICT_EN[sign_id]
    label_rows.append({
        "class_id": sign_to_idx[sign_id],
        "sign_id": sign_id,
        "sign_th": th,
        "sign_en": en,
    })
  write_csv(
      ANN_DIR / "sign_labels.csv",
      ["class_id", "sign_id", "sign_th", "sign_en"],
      label_rows,
  )

  # 2. อ่านและรวมข้อมูลระดับคำศัพท์ (Expert + User Sign)
  all_sign_rows = []

  with open(
      META_DIR / "expert_metadata.csv", mode="r", encoding="utf-8-sig"
  ) as f:
    for r in csv.DictReader(f):
      sign_id = r["sign_id"].strip()
      th, en = SIGN_DICT_EN.get(sign_id, (r["sign_clean"], ""))
      orig_id = r["original_video_id"].strip() or r["video_id"].strip()
      all_sign_rows.append({
          "video_id": r["video_id"].strip(),
          "original_video_id": orig_id,
          "class_id": sign_to_idx.get(sign_id, -1),
          "sign_id": sign_id,
          "sign_th": th,
          "sign_en": en,
          "source_type": f"expert_{r['source_group'].strip()}",
          "is_augmented": r["is_augmented"].strip(),
          "frames": r["frames_extracted"].strip(),
          "fps": r["fps_extracted"].strip(),
          "landmark_path": r["landmark_path"].strip(),
          "video_path": r["video_path"].strip(),
      })

  with open(
      META_DIR / "user_sign_metadata.csv", mode="r", encoding="utf-8-sig"
  ) as f:
    for r in csv.DictReader(f):
      sign_id = r["sign_id"].strip()
      th, en = SIGN_DICT_EN.get(sign_id, (r["sign_clean"], ""))
      vid = r["video_id"].strip()
      all_sign_rows.append({
          "video_id": vid,
          "original_video_id": vid,
          "class_id": sign_to_idx.get(sign_id, -1),
          "sign_id": sign_id,
          "sign_th": th,
          "sign_en": en,
          "source_type": "user_sign",
          "is_augmented": "False",
          "frames": r["frames_extracted"].strip(),
          "fps": r["fps_extracted"].strip(),
          "landmark_path": r["landmark_path"].strip(),
          "video_path": r["video_path"].strip(),
      })

  # แบ่ง Train / Val / Test (80 / 10 / 10) โดยจัดกลุ่มตาม (sign_id, original_video_id) ป้องกัน Data Leakage
  groups_by_class = defaultdict(list)
  seen_groups = set()
  for r in all_sign_rows:
    key = (r["sign_id"], r["original_video_id"])
    if key not in seen_groups:
      seen_groups.add(key)
      groups_by_class[r["sign_id"]].append(r["original_video_id"])

  orig_to_split = {}
  for sign_id, orig_list in groups_by_class.items():
    random.shuffle(orig_list)
    n = len(orig_list)
    n_train = max(1, int(round(n * 0.8)))
    n_val = max(1, int(round(n * 0.1))) if n >= 3 else 0
    for idx, oid in enumerate(orig_list):
      if idx < n_train:
        orig_to_split[oid] = "train"
      elif idx < n_train + n_val:
        orig_to_split[oid] = "val"
      else:
        orig_to_split[oid] = "test"

  sign_splits = {"train": [], "val": [], "test": []}
  for r in all_sign_rows:
    sp = orig_to_split[r["original_video_id"]]
    r["split"] = sp
    sign_splits[sp].append(r)

  sign_fields = [
      "video_id",
      "original_video_id",
      "class_id",
      "sign_id",
      "sign_th",
      "sign_en",
      "source_type",
      "is_augmented",
      "frames",
      "fps",
      "landmark_path",
      "video_path",
      "split",
  ]
  for sp_name, rows in sign_splits.items():
    write_csv(SPLIT_DIR / f"sign_{sp_name}.csv", sign_fields, rows)

  # 3. จัดการข้อมูลระดับประโยค (Sentence Gloss + Train/Val/Test)
  sentence_rows = []
  unique_sentences = {}

  with open(
      META_DIR / "sentence_metadata.csv", mode="r", encoding="utf-8-sig"
  ) as f:
    for r in csv.DictReader(f):
      sent_id = r["sentence_id"].strip()
      gloss_th = r["sentence_clean"].strip()
      sent_en = gloss_to_english(gloss_th)

      if sent_id not in unique_sentences:
        unique_sentences[sent_id] = {
            "sentence_id": sent_id,
            "gloss_sequence_id": sent_id.replace("__", " "),
            "gloss_th": gloss_th,
            "sentence_en": sent_en,
        }

      sentence_rows.append({
          "video_id": r["video_id"].strip(),
          "sentence_id": sent_id,
          "gloss_sequence_id": sent_id.replace("__", " "),
          "gloss_th": gloss_th,
          "sentence_en": sent_en,
          "frames": r["frames_extracted"].strip(),
          "fps": r["fps_extracted"].strip(),
          "landmark_path": r["landmark_path"].strip(),
          "video_path": r["video_path"].strip(),
      })

  # บันทึกตารางประโยคทั้งหมด (data/annotations/sentence_gloss.csv)
  sorted_sents = sorted(
      unique_sentences.values(), key=lambda x: x["sentence_id"]
  )
  for idx, item in enumerate(sorted_sents):
    item["sentence_class_id"] = idx
  write_csv(
      ANN_DIR / "sentence_gloss.csv",
      [
          "sentence_class_id",
          "sentence_id",
          "gloss_sequence_id",
          "gloss_th",
          "sentence_en",
      ],
      sorted_sents,
  )

  # แบ่ง Train / Val / Test (80 / 10 / 10) สำหรับประโยค 252 คลิป (กระจายครบทุกชุด)
  random.shuffle(sentence_rows)
  n_sent = len(sentence_rows)
  n_train = int(round(n_sent * 0.8))
  n_val = int(round(n_sent * 0.1))

  sent_splits = {"train": [], "val": [], "test": []}
  for idx, item in enumerate(sentence_rows):
    if idx < n_train:
      sp = "train"
    elif idx < n_train + n_val:
      sp = "val"
    else:
      sp = "test"
    item["split"] = sp
    sent_splits[sp].append(item)

  sent_fields = [
      "video_id",
      "sentence_id",
      "gloss_sequence_id",
      "gloss_th",
      "sentence_en",
      "frames",
      "fps",
      "landmark_path",
      "video_path",
      "split",
  ]
  for sp_name, rows in sent_splits.items():
    write_csv(SPLIT_DIR / f"sentence_{sp_name}.csv", sent_fields, rows)

  print("สร้างไฟล์ Label, Gloss และแบ่งชุดข้อมูล Train / Val / Test สำเร็จ!")
  print(
      "\n[1] ไฟล์ Label และ Gloss (data/annotations/):"
      f"\n    - sign_labels.csv ({len(label_rows)} คลาส)"
      f"\n    - sentence_gloss.csv ({len(sorted_sents)} รูปแบบประโยค)"
  )
  print(
      "\n[2] ชุดข้อมูลระดับคำศัพท์ (data/splits/):"
      f"\n    - sign_train.csv : {len(sign_splits['train']):,} แถว"
      f"\n    - sign_val.csv   : {len(sign_splits['val']):,} แถว"
      f"\n    - sign_test.csv  : {len(sign_splits['test']):,} แถว"
  )
  print(
      "\n[3] ชุดข้อมูลระดับประโยค (data/splits/):"
      f"\n    - sentence_train.csv : {len(sent_splits['train']):,} แถว"
      f"\n    - sentence_val.csv   : {len(sent_splits['val']):,} แถว"
      f"\n    - sentence_test.csv  : {len(sent_splits['test']):,} แถว"
  )


if __name__ == "__main__":
  main()