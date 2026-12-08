# Qué hace falta para empaquetar ZEMDARIS en otro PC

Tomado el 2026-12-08 del PC de la casa, que empaqueta el APK y el Windows sin errores. Motor de este PC: **UE 5.8.0** (CL 55116800).
El PC de la feria tiene UE 5.8.4: las versiones exigidas por el motor hay que confirmarlas allí en `Engine/Config/Android/Android_SDK.json` y `Engine/Config/Windows/Windows_SDK.json`. Si difieren de esta lista, mandan esos archivos.

## 1. Motor
En Epic Games Launcher → UE 5.8 → Options, marcar **Android**. Windows viene con el motor.
- `Engine/Binaries/Android` ocupa 2,1 GB aquí. El componente completo ocupa más; no medí el total.

## 2. Android
| Pieza | Versión aquí | Exigida por UE 5.8.0 | Tamaño |
|---|---|---|---|
| SDK platform | android-34 | android-34 | 122 MB |
| build-tools | 35.0.1 | 35.0.1 | 139 MB |
| NDK | 27.2.12479018 (r27c) | 27.2.12479018 (r27c a r29) | 2,3 GB |
| cmake | 3.22.1 | 3.22.1 | 44 MB |
| platform-tools (adb) | 37.0.0 | — | 17 MB |
| cmdline-tools | latest | — | 167 MB |
| JDK | 17.0.11, el `jbr` que trae Android Studio | — | 93 MB |

No hacen falta `emulator` (973 MB) ni `system-images` (2,2 GB).

**Rutas aquí:** SDK en `%LOCALAPPDATA%\Android\Sdk`; NDK en `%LOCALAPPDATA%\Android\Sdk\ndk\27.2.12479018`; JDK en `C:\Program Files\Android\Android Studio\jbr`.

**Variables de entorno:**
- `ANDROID_HOME` = carpeta del SDK
- `NDKROOT` y `NDK_ROOT` = carpeta del NDK
- `JAVA_HOME` = carpeta del JDK

**`%LOCALAPPDATA%\Unreal Engine\Engine\Config\UserEngine.ini`** (no está en el repo; se llena desde Project Settings → Android SDK): `SDKPath`, `NDKPath`, `JavaPath` con las rutas de arriba, `SDKAPILevel=android-34`, `NDKAPILevel=android-29`.

**`VR_Test/Config/DefaultEngine.ini`** (viene en el repo, no se cambia): `MinSDKVersion=32`, `TargetSDKVersion=32`, `bPackageForMetaQuest=True`, `bPackageForOpenXRImmersive=True`, `bBuildForES31=False`.

**Internet:** Gradle 8.7 y sus dependencias se bajan la primera vez que se empaqueta. Hacer el primer paquete con buena conexión.

## 3. Windows
- Visual Studio Community 2022, 17.14 (17.14.36327.8)
- Carga de trabajo **Desarrollo de juegos con C++** (`NativeGame`)
- MSVC 14.44.35207 (`VC.Tools.x86.x64`), 1,9 GB
- Windows SDK 10.0.26100 (también está el 10.0.22621)
- .NET SDK instalados: 3.1.426 y 8.0.301

Que este PC lo tenga no prueba que todo sea imprescindible para el robot de Windows.

## 4. Firma del APK
- Keystore: **`debug.keystore`**, en `%USERPROFILE%\.android\`. Está **fuera del repo**.
- Es la clave de depuración que Android crea en cada PC, así que **la del otro PC será distinta**.
- Huella SHA-256 del certificado, igual en el keystore y en el APK del PAQUETE 4:
  `8B:53:50:9B:41:2D:A5:85:DD:AB:AF:2E:F5:93:A8:A9:BF:D8:CE:9F:83:8F:72:6C:AD:79:1F:68:6D:1E:7A:51`
- Con otra clave, las gafas rechazan la actualización (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`). Dos salidas:
  1. Llevar este `debug.keystore` en un USB a `%USERPROFILE%\.android\` del otro PC **antes** de empaquetar, guardando aparte el que haya allí. No pasarlo por GitHub ni por una nube.
  2. Desinstalar solo `com.almadigital.zemdaris` e instalar de nuevo. Se pierden sus datos y hay que volver a guardar la IP del espejo.

## 5. Para instalar, no para empaquetar
En la feria basta con `adb` (platform-tools, 17 MB) y el zip del borrador: los APK de este PC se instalan encima sin problema, porque van firmados con la misma clave.
