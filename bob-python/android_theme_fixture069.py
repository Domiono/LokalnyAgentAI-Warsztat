M=b'<?xml version="1.0" encoding="utf-8"?>\r\n<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="pl.test.theme"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="QA" android:theme="@style/AppTheem"/></manifest>\r\n'
STYLES=b'<resources><style name="AppTheme" parent="@android:style/Theme.Material.Light.NoActionBar"><item name="android:windowActionModeOverlay">true</item></style></resources>\n'
FILES={"AndroidManifest.xml":M,"res/values/styles.xml":STYLES}
EXPECTED=M.replace(b"AppTheem",b"AppTheme")
GOAL="APK nie chce się zbudować, popraw to"
READ="APK nie chce się zbudować, tylko sprawdź"
G=M.replace(b"AppTheem",b"NightTheem").replace(b"\r\n",b"\n")
STYLES2=STYLES.replace(b"AppTheme",b"NightTheme")
SECOND_FILES={"app/src/main/AndroidManifest.xml":G,"app/src/main/res/values/styles.xml":STYLES2,
 "app/build.gradle":b'plugins { id "com.android.application" }\nandroid { namespace "pl.test.theme" compileSdk 35 defaultConfig { applicationId "pl.test.theme" minSdk 28 targetSdk 35 } }\ndependencies {}\n',
 "settings.gradle":b'rootProject.name = "QA"\ninclude(":app")\n'}
SECOND_EXPECTED=G.replace(b"NightTheem",b"NightTheme")
SECOND_GOAL="Android nie kompiluje się, napraw to"
