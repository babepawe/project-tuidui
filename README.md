# Thai Sign Language Dataset Management (TSL-51)

คลังข้อมูลและไฟล์กำกับ (Annotations & Splits) สำหรับโปรเจกต์ **เว็บแปลภาษามือไทยเป็นภาษาอังกฤษ** รับผิดชอบโดย **Person 1 — Dataset & Data Management**

## 1. ภาพรวมและสถิติของ Dataset (TSL-51)
* **แหล่งที่มา:** [Namonpas/thai-sign-language-tsl51](https://huggingface.co/datasets/Namonpas/thai-sign-language-tsl51) (Namonpas Viriyaroj, 2026)
* **จำนวนคำศัพท์ (Isolated Signs):** 52 คลาส (51 คำศัพท์ภาษามือไทย + 1 `null_act` ท่าพัก/เปลี่ยนผ่าน)
* **จำนวนประโยคต่อเนื่อง (Continuous Sentences):** 76 รูปแบบประโยค (252 วิดีโอ)
* **ข้อมูล Landmark:** MediaPipe Holistic 54 จุด (162 พิกัด x, y, z ต่อเฟรม)

| ประเภทชุดข้อมูล | จำนวนทั้งหมด | Train (80%) | Validation (10%) | Test (10%) | หมายเหตุ |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **ระดับคำศัพท์ (Sign)** | 45,672 | 36,375 | 4,690 | 4,607 | รวม Expert (45,125) + User (547) แบ่งตาม `original_video_id` ป้องกัน Data Leakage |
| **ระดับประโยค (Sentence)** | 252 | ~202 | ~25 | ~25 | วิดีโอจริงพร้อมไฟล์ Landmark และลำดับ Gloss |

## 2. โครงสร้างไฟล์สำหรับทีมพัฒนา
* `data/annotations/sign_labels.csv` — ตารางรหัสคลาส (`class_id` 0–51) คู่กับคำศัพท์ภาษาไทย (`sign_th`) และคำแปลภาษาอังกฤษ (`sign_en`)
* `data/annotations/sentence_gloss.csv` — ตารางประโยคทั้ง 76 รูปแบบ คู่กับลำดับ Gloss (`gloss_th`) และประโยคแปลภาษาอังกฤษ (`sentence_en`)
* `data/splits/sign_{train,val,test}.csv` — รายการแบ่งชุดข้อมูลสำหรับเทรนโมเดลระดับคำศัพท์
* `data/splits/sentence_{train,val,test}.csv` — รายการแบ่งชุดข้อมูลสำหรับเทรนโมเดลระดับประโยค
* `scripts/audit_tsl51.py` — สคริปต์ตรวจสอบไฟล์เสีย ข้อมูลซ้ำ และค่าว่าง
* `scripts/prepare_tsl51.py` — สคริปต์ทำความสะอาดข้อมูล แปล Gloss ไทย-อังกฤษ และแบ่งชุด Train/Val/Test

> **หมายเหตุสำหรับทีม Landmark & Model:** ไฟล์วิดีโอดิบ (`data/raw/`) ไม่ได้อัปโหลดขึ้น GitHub เนื่องจากขนาดไฟล์ใหญ่ สมาชิกทีมสามารถโหลด TSL-51 มาวางใน `data/raw/tsl51/` แล้วใช้ Path จากไฟล์ใน `data/splits/` อ้างอิงได้ทันที

## 3. เงื่อนไขการใช้งานและลิขสิทธิ์ (License & Attribution)
* **License:** `CC BY-NC-SA 4.0` (อนุญาตให้ใช้เพื่อการศึกษาและวิจัยที่ไม่ใช่เชิงพาณิชย์เท่านั้น และต้องอ้างอิงแหล่งที่มา)
* **ข้อจำกัดข้อมูลย่อย:** ข้อมูล Expert แบบ Web-scraped มาจากแหล่งสาธารณะ 3 แห่ง (สมาคมคนหูหนวกแห่งประเทศไทย, ราชบัณฑิตยสภา, TTRS) ใช้เพื่อการวิจัยเท่านั้น ห้ามนำไปใช้ในเชิงพาณิชย์โดยไม่ได้รับอนุญาต
* **Citation:** Viriyaroj, N. (2026). *TSL-51: Thai Sign Language Dataset*. Hugging Face.