# ผลตรวจ OpenZeekr 0.3.1

ตรวจวันที่ 4 ธันวาคม 2026

## ข้อสรุป

แก้ซอร์สและสร้าง APK ใหม่ได้ โครงการใช้ Kotlin / Jetpack Compose และไลเซนส์ MIT ต้องคง LICENSE และข้อความลิขสิทธิ์เดิมไว้เมื่อแจกจ่าย

แนะนำใช้ซอร์ส tag v0.3.1 เป็นฐานในการพัฒนา ไม่จำเป็นต้องแปลง DEX กลับเป็น Java เพราะมีโค้ดต้นฉบับตรงรุ่นแล้ว

นี่คือแอปบนโทรศัพท์สำหรับเชื่อมบัญชี Zeekr และรถผ่านคลาวด์ / Bluetooth ไม่ใช่ตัวติดตั้ง APK ในจอกลางรถ และไม่ใช่ CarPlay receiver แบบ Z-PLAY

## ยืนยันไฟล์ที่มีอยู่

- APK: ../openzeekr-0.3.1.apk
- ขนาด: 90,659,860 bytes
- SHA-256: 82eacbb39ea3ce5acc9d702f7ceed52670e3efd39ec36cf74bff43d6a9b6ddff
- ค่าแฮชตรงกับ release asset ของผู้พัฒนาที่ GitHub
- applicationId ตามซอร์ส: com.openzeekr.app
- versionName: 0.3.1
- versionCode: 24
- รายการ DEX / native libraries / จำนวนภาพรถ ดู ../apk-inspection.json
- ตรวจ ZIP และแฮชของ APK แล้ว ยังไม่ได้ตรวจลายเซ็น APK ด้วย apksigner และไม่ได้ decompile DEX

## ซอร์สในโฟลเดอร์นี้

- Repository: https://github.com/borconi/openzeekr
- Release: https://github.com/borconi/openzeekr/releases/tag/v0.3.1
- Source tree: 5dad8e2d35b64ceb8f6f76b4a58b2443e2b42260
- เป็น source snapshot ที่นำไฟล์มาจาก GitHub ผ่านตัวเชื่อมต่อ เพราะ git clone และการดาวน์โหลด ZIP โดยตรงติด DNS ในสภาพแวดล้อมนี้
- ไม่ใช่ Git clone และไม่มีประวัติ commit ในเครื่อง
- ไฟล์ข้อความจาก upstream มี 369 ไฟล์
- ไฟล์ไบนารีใน upstream มี 16 ไฟล์ ตรวจรายการและ Git blob SHA-1 ที่ tools/source-binaries.json
- กู้คืนไบนารีจาก APK ได้ 6 ไฟล์: ฟอนต์ 3 ไฟล์ และไฟล์ raw certificate 3 ไฟล์ โดยตรวจ Git blob SHA-1 ตรง upstream
- นำ gradle/wrapper/gradle-wrapper.jar และ aa/src/main/res/raw/gg.pfx กลับมาแล้วพร้อมตรวจ Git blob SHA-1 ตรงแท็ก v0.3.1 คงเหลือภาพ PNG ส่งออกงานออกแบบใน branding/export อีก 8 ไฟล์ ไอคอนที่แอปใช้ปัจจุบันเป็น vector ที่สร้างจาก SVG ของผู้ใช้
- โฟลเดอร์นี้จึงพร้อมอ่านและแก้ซอร์ส แต่ยังไม่ใช่ชุดที่บิลด์ได้ครบในสภาพแวดล้อมปัจจุบัน
- tools/Restore-SourceFiles.ps1 กู้คืนไบนารีจาก APK ได้เฉพาะไฟล์ที่แฮชตรง upstream ทุกไบต์ และดาวน์โหลดไฟล์ที่เหลือได้เมื่อใช้ -Download บนเครื่องที่ต่ออินเทอร์เน็ตได้
- ไม่ดึงค่าคีย์เชื่อมต่อจาก libozsecrets.so และไม่สร้างไฟล์ secrets.properties ที่มีค่าจริง

## จุดที่ใช้แก้ไข

| งาน | ไฟล์ / โฟลเดอร์ |
| --- | --- |
| ชื่อแอป | app/src/main/res/values/strings.xml และไฟล์แปลแต่ละภาษา |
| ไอคอนโทรศัพท์ | app/src/main/res/drawable/ic_launcher_*.xml และ app/src/main/res/mipmap-anydpi-v26/ |
| สีและตัวอักษร | app/src/main/java/com/openzeekr/app/ui/theme/Theme.kt |
| หน้าหลัก / เมนู | app/src/main/java/com/openzeekr/app/ui/AppRoot.kt |
| หน้าสถานะรถ | VehicleScreen.kt และ VehicleStudio.kt ในโฟลเดอร์ ui |
| เข้าสู่ระบบ / ตั้งค่า | OnboardingScreen.kt, SetupScreen.kt, SettingsScreen.kt และรุ่น *Studio.kt ใน ui |
| ภาษาไทย | เพิ่ม app/src/main/res/values-th/strings.xml, strings_studio.xml และ core/src/main/res/values-th/strings.xml; เพิ่ม wear/src/main/res/values-th/strings.xml หากทำแอปนาฬิกาด้วย |
| package, เวอร์ชัน, signing | app/build.gradle.kts; ถ้าทำ Wear ต้องจัดให้ตรงกับ wear/build.gradle.kts |
| ภูมิภาคและเซิร์ฟเวอร์ | core/src/main/java/com/openzeekr/app/net/Region.kt |
| ค่าเริ่มต้นและคีย์ | core/src/main/java/com/openzeekr/app/config/SecretsConfig.kt |
| ขั้นตอน login | core/src/main/java/com/openzeekr/app/net/AccountLogin.kt |
| Header / ตัวตนแอปที่ใช้กับเซิร์ฟเวอร์ | core/src/main/java/com/openzeekr/app/net/ZeekrConst.kt |
| กุญแจ Bluetooth | core/src/main/java/com/openzeekr/app/ble/ |
| คำสั่งควบคุมรถ | core/src/main/java/com/openzeekr/app/remote/ |
| ตรวจอัปเดต | core/src/main/java/com/openzeekr/app/net/UpdateChecker.kt |
| Android Auto ฝั่งโทรศัพท์ | aa/ และ ui/AndroidAutoScreen.kt |
| Wear OS | wear/ |

## สิ่งที่ต้องจัดการก่อนทำรุ่นของเรา

1. **คีย์เชื่อมต่อ**: ซอร์สสาธารณะบิลด์โดยไม่มีคีย์ได้ แต่จะยังล็อกอิน/ใช้งานรถจริงไม่ได้จนกว่าจะตั้งค่าคีย์ที่ถูกต้องใน Settings หรือไฟล์ local ที่ upstream กำหนด ต้องตรวจชุดคีย์ให้ตรงภูมิภาค ไม่ควรใส่คีย์ใน Git
2. **SEA / ไทย**: มี SEA อยู่แล้ว โดยค่า country เริ่มต้นเป็น SG และเปลี่ยนได้ใน Settings ซอร์สระบุว่า SEA ยังไม่ยืนยันครบทุกความสามารถกับรถจริง จึงยังสรุปไม่ได้ว่ากุญแจ BLE จะใช้กับ ZEEKR 7X ไทยได้ทันที ควรตรวจ login → รายการรถ → สถานะรถ → cloud commands → BLE ตามลำดับ
3. **0.3.1 login hotfix**: ZeekrConst.kt เปลี่ยน appversion เป็น 1.6.0 และ device-name อ้างอิง Pixel 7 ที่กำหนดไว้ในโค้ด ไม่ใช่ Build.MODEL จริงตามที่ข้อความ release อาจทำให้เข้าใจ ต้องคงพฤติกรรมนี้ไว้ใน baseline จนทดสอบการปรับใหม่ได้
4. **ลายเซ็น APK**: ซอร์สไม่มี private signing key ของผู้พัฒนา รุ่นที่เซ็นด้วยกุญแจใหม่จึงติดตั้งทับแอปเดิม package เดียวกันโดยตรงไม่ได้ ทางเลือกคือใช้ applicationId ใหม่สำหรับแอปแยก หรือถอนเดิมก่อนติดตั้ง ซึ่งต้องตั้งค่ากุญแจและข้อมูลใหม่
5. **นาฬิกา**: Phone / Wear Data Layer ต้องใช้ applicationId และลายเซ็นที่เข้าคู่กัน หากเปลี่ยนชื่อ package ต้องตรวจ service / component / JNI / ProGuard ที่อ้างชื่อเดิมด้วย ไม่ควรค้นหาแล้วแทนทุกคำแบบอัตโนมัติ
6. **ช่องทางอัปเดต**: UpdateChecker.kt ยังชี้ release ของ borconi/openzeekr ต้องกำหนดช่องทางรุ่นของเราให้ชัดเจนก่อนแจกจ่าย
7. **ภาพรถ**: APK มี assets/cars รวมภาพ 7X และชิ้นส่วน hero3d แต่ GitHub ไม่รวมภาพเหล่านี้ README ระบุว่าหากไม่มีภาพก็ยังบิลด์และเปิดแอปได้ หากนำภาพมาใช้ต้องจัดการสิทธิ์ของภาพแยกจากไลเซนส์โค้ด
8. **ข้อจำกัดฟีเจอร์**: มีโค้ด remote parking และ sentry แต่ README ระบุข้อจำกัดด้านรถ/เซิร์ฟเวอร์ การเปลี่ยน UI หรือบิลด์ใหม่อย่างเดียวไม่ได้ยืนยันว่าฟีเจอร์เหล่านี้จะใช้งานได้

## เครื่องมือที่ซอร์สรุ่นนี้ใช้จริง

| ส่วน | เวอร์ชัน |
| --- | --- |
| JDK | 17 แบบเต็มที่มี jlink |
| Gradle wrapper | 8.9 |
| Android Gradle Plugin | 8.7.2 |
| Kotlin | 2.1.0 |
| compileSdk | 35 |
| targetSdk | 34 |
| minSdk | 26 หรือ Android 8 |
| NDK | 27.0.12077973 |
| CMake | 3.22.1 |
| Android Auto feature | หน้าจอเปิดใช้เมื่อ Android API 33 ขึ้นไป |

เอกสาร docs/DEVELOPMENT.md ยังยกตัวอย่างติดตั้ง platform 34 แต่ build.gradle.kts ของทั้ง app/core/aa กำหนด compileSdk 35 จึงต้องมี platform 35 ด้วย

- Android Studio: https://developer.android.com/studio
- JDK 17: https://adoptium.net/temurin/releases/?version=17

## คำสั่งเตรียมและบิลด์บน Windows

เปิด PowerShell ในโฟลเดอร์ openzeekr นี้ หลังติดตั้ง JDK 17 และ Android SDK แล้ว:

~~~powershell
# กู้ไฟล์ไบนารีที่ยังขาดจาก upstream โดยตรวจแฮชทุกไฟล์
.\tools\Restore-SourceFiles.ps1 -Download

# SDK Manager อยู่ใต้ SDK/cmdline-tools/latest/bin
# เรียก sdkmanager.bat ด้วย full path หากยังไม่อยู่ใน PATH
sdkmanager.bat --licenses
sdkmanager.bat --install "platform-tools" "platforms;android-35" "build-tools;34.0.0" "ndk;27.0.12077973" "cmake;3.22.1"
~~~

กำหนด JAVA_HOME ให้เป็น JDK 17 และตั้ง SDK ผ่าน local.properties โดยใช้ path ของเครื่องจริง เช่น:

~~~properties
sdk.dir=C:/Users/user/AppData/Local/Android/Sdk
~~~

~~~powershell
# baseline บนโทรศัพท์
.\gradlew.bat :app:assembleDebug

# การตรวจทั้งหมดที่ upstream กำหนด: build, JVM tests, lint และ release build
.\gradlew.bat verify
~~~

Debug APK จะอยู่ที่ app/build/outputs/apk/debug/app-debug.apk ส่วน release ต้องตั้ง keystore.properties ของเราเองตาม keystore.properties.example

## สถานะการตรวจ

- ตรวจแฮช APK และอ่านโครงสร้าง ZIP แล้ว
- อ่านซอร์ส tag v0.3.1, build configuration, manifest, region, login, BLE entry points และข้อกำหนด upstream แล้ว
- ยังไม่มีการเปลี่ยน UI, package, login หรือพฤติกรรมควบคุมรถ
- ยังไม่มี APK ใหม่ที่บิลด์จากซอร์สชุดนี้
- พบ JDK 17 ที่ใช้งานได้แล้ว และตรวจ Android resource compilation, ไวยากรณ์ Kotlin ที่แก้ 17 ไฟล์ กับ OTP policy unit tests 4 ข้อผ่านแล้ว ยังไม่รัน Gradle build / ชุดทดสอบทั้งโครงการ / lint เพราะไม่พบ Android SDK ที่เข้าถึงได้ และ Gradle 8.9 ไม่อยู่ใน cache การดาวน์โหลด dependency โดยตรงยังติด DNS รายละเอียดสถานะปัจจุบันอยู่ใน CHANGE-NOTE-TH.md
- ยังไม่ได้ทดสอบบัญชีหรือเชื่อมต่อรถจริง
