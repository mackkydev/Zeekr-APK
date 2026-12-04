# อัปเดต Z-MORE ผ่านแอป

1. ติดตั้ง APK ที่เซ็นแล้วจาก Releases ของ `mackkydev/Zeekr-APK` เป็นครั้งแรก
2. เปิด ตั้งค่า → เกี่ยวกับ → อัปเดต Z-MORE
3. กดดาวน์โหลด จากนั้นกดติดตั้งอัปเดต
4. ครั้งแรก Android อาจให้อนุญาต Z-MORE ติดตั้งแอป เมื่ออนุญาตแล้วกลับมาหน้าเดิม
5. ยืนยันติดตั้งในหน้าของ Android ข้อมูลแอปจะคงอยู่เมื่อ package ID และกุญแจเซ็นตรงกัน

แอปตรวจรุ่นใหม่เมื่อเริ่มทำงานด้วย และแสดงปุ่มเข้าสู่หน้าดาวน์โหลดเมื่อพบรุ่นใหม่ ไม่มีการติดตั้งแบบเงียบ

## ช่องทางเผยแพร่

ใช้เฉพาะ GitHub Releases ของรีโปนี้ ดาวน์โหลด asset ชื่อ `Z-MORE.apk` ซึ่งมี SHA256 จาก GitHub API และมีขนาดไม่เกิน 256 MiB ไม่ดาวน์โหลด APK จาก OpenZeekr upstream มาเป็นตัวอัปเดต

ก่อนเปิดหน้าติดตั้ง จะตรวจขนาดไฟล์, SHA256, package ID, versionCode ที่สูงกว่ารุ่นติดตั้ง และลายเซ็นที่ตรงกัน การดาวน์โหลดผิดพลาดและไฟล์บางส่วนจะแสดงข้อผิดพลาดและถูกลบ ไฟล์อยู่ใน cache ส่วนตัวของแอปและแชร์ผ่าน FileProvider แบบอ่านเท่านั้น ไม่ขอสิทธิ์จัดการไฟล์ทั้งหมด

## การสร้างรุ่นใหม่

Workflow `.github/workflows/android.yml` ทำงานเมื่อ push เข้า main หรือกด Run workflow:

- ติดตั้ง Android toolchain แล้วตรวจ build / unit tests / lint / release build
- ใช้ชื่อรุ่น `1.0.<GitHub run number>` และ versionCode `10000 + run number`
- เมื่อมี signing secrets ครบ จึงสร้าง Release พร้อม `Z-MORE.apk` และ `SHA256SUMS`
- หากยังไม่มี signing secrets จะมีเฉพาะ APK สำหรับตรวจงานใน Actions artifacts และยังไม่เผยแพร่เป็นช่องทางอัปเดต

เพิ่ม Repository secrets ครั้งเดียว: `ZMORE_KEYSTORE_BASE64`, `ZMORE_STORE_PASSWORD`, `ZMORE_KEY_ALIAS`, `ZMORE_KEY_PASSWORD` ค่าอยู่ใน `.signing/github-secrets.json` บนเครื่องนี้ มีหน้าช่วยคัดลอก `.signing/setup-github-secrets.html` อย่านำโฟลเดอร์ .signing ขึ้น Git

กุญแจใหม่นี้แตกต่างจากผู้สร้าง OpenZeekr จึงติดตั้งทับ APK ต้นฉบับที่เซ็นด้วยกุญแจอื่นไม่ได้ การติดตั้งครั้งแรกต้องจัดการแอปเดิมก่อน หลังจากติดตั้งรุ่นที่เซ็นด้วยกุญแจนี้แล้ว รุ่นต่อไปจึงอัปเดตทับผ่านแอปได้ เก็บสำรองโฟลเดอร์ .signing เพื่อรักษาความสามารถในการอัปเดตในอนาคต

## ขอบเขตการตรวจสอบ

การตรวจแบบ local ใช้ AAPT2 และ Kotlin parser กับ unit tests ที่รันได้โดยไม่มี Android SDK การดาวน์โหลด ติดตั้ง การกลับจากหน้าสิทธิ์ และการอัปเดตทับข้อมูลเดิมยังต้องทดสอบกับ Android จริง ดูผล build ใน Actions ก่อนใช้ APK
