# Z-MORE

แอป Android สำหรับ Zeekr พัฒนาต่อจาก [OpenZeekr v0.3.1](https://github.com/borconi/openzeekr/tree/v0.3.1) ภายใต้ MIT

- ชื่อและโลโก้ Z-MORE พร้อมไอคอนโทรศัพท์จาก logo-zeekrW.svg
- เมนูภาษาไทย / English / ตามระบบ
- แถบล่าง 5 ปุ่ม: กุญแจ → ความปลอดภัย → รถ → กำหนดเวลา → ตั้งค่า
- ซ่อนเฉพาะเมนู Location โดยยังคงระบบอ่านและส่งพิกัดตามต้นฉบับ
- เพิ่มการเข้าสู่ระบบด้วย OTP อีเมลแบบทดลอง: ยังต้องยืนยัน API กับบัญชีและภูมิภาคจริง
- ดาวน์โหลดและเปิดติดตั้งอัปเดตจาก GitHub Releases ภายในแอป พร้อมตรวจไฟล์และลายเซ็น
- Application ID โทรศัพท์และ Wear: `com.mackkydev.zeekrapp` แยกจาก OpenZeekr ต้นฉบับ ติดตั้งคู่กันได้

## ดาวน์โหลดและอัปเดต

ดาวน์โหลด `Z-MORE.apk` จาก [Releases](https://github.com/mackkydev/Zeekr-APK/releases/latest) เมื่อมีรุ่นที่เซ็นแล้วเผยแพร่ ติดตั้งครั้งแรก จากนั้นใช้ ตั้งค่า → เกี่ยวกับ → อัปเดต Z-MORE สำหรับรุ่นถัดไป

[คู่มือระบบอัปเดตและ signing](docs/APP-UPDATES-TH.md) · [สถานะ OTP](docs/EMAIL-OTP.md) · [รายการเปลี่ยนแปลง](CHANGE-NOTE-TH.md)

## Build

ใช้ JDK 17, Android SDK platform 35, NDK 27.0.12077973 และ CMake 3.22.1

```powershell
python tools/restore_build_assets.py
python tools/restore_car_assets.py
.\gradlew.bat verify
```

Linux/macOS ใช้ `./gradlew verify` ภาพรถไม่ถูกเก็บใน Git ตาม upstream โดย helper จะดาวน์โหลด APK v0.3.1 และตรวจ SHA256 ก่อนคืนเฉพาะภาพรถสำหรับ build หรือใช้ `--apk <พาธ APK เดิม>` เพื่อทำแบบ local

GitHub Actions ตรวจทั้งโครงการเมื่อ push เข้า main และจะเผยแพร่ APK อัปเดตอัตโนมัติหลังตั้งค่า signing secrets ครบ

ไม่เก็บรหัสบัญชีรถ, API secrets, Firebase configuration, private signing key หรือไฟล์ signing passwords ในรีโป ตัวแอป clean build ต้องนำเข้าการตั้งค่าบัญชี/ภูมิภาคที่เหมาะสม

## ที่มาและข้อจำกัด

[README ต้นฉบับ](README-UPSTREAM.md) และ [LICENSE](LICENSE) เก็บเครดิตผู้สร้างเดิมไว้ การปรับหน้าตาและระบบอัปเดตไม่ได้แก้ความเสี่ยง Android Auto หรือเปลี่ยนผู้ถือกุญแจถอดรหัส log ของ upstream

ภาพรถที่เห็นเป็นการประกอบภาพที่เรนเดอร์จากโมเดลไว้ล่วงหน้า ไม่มีไฟล์ mesh 3D ใน APK ที่ตรวจ
