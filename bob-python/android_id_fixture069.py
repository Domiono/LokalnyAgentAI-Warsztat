MANIFEST=b'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="pl.test.widget"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:theme="@android:style/Theme.Material.Light.NoActionBar"><activity android:name=".MainActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n'
LAYOUT=b'<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:layout_width="match_parent" android:layout_height="match_parent"><TextView android:id="@+id/status_label" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Ready"/></LinearLayout>\n'
JAVA=b'package pl.test.widget;\r\nimport android.app.Activity;\r\nimport android.os.Bundle;\r\nimport android.widget.TextView;\r\npublic class MainActivity extends Activity {\r\n @Override public void onCreate(Bundle b) {\r\n  super.onCreate(b);\r\n  setContentView(R.layout.screen);\r\n  TextView label = findViewById(R.id.stauts_label);\r\n  label.setText("OK");\r\n }\r\n}\r\n'
PATH="src/pl/test/widget/MainActivity.java"
FILES={"AndroidManifest.xml":MANIFEST,"res/layout/screen.xml":LAYOUT,PATH:JAVA}
EXPECTED=JAVA.replace(b"stauts_label",b"status_label")
GOAL="Po dodaniu pola tekstowego APK nie chce się zbudować, popraw to"
READ="Po dodaniu pola tekstowego APK nie chce się zbudować, tylko sprawdź"
SECOND_PATH="app/src/main/java/pl/test/widget/MainActivity.java"
SECOND_JAVA=JAVA.replace(b"TextView",b"Button").replace(b"stauts_label",b"submti_button").replace(b"\r\n",b"\n")
SECOND_LAYOUT=LAYOUT.replace(b"TextView",b"Button").replace(b"status_label",b"submit_button")
SECOND_FILES={"app/src/main/AndroidManifest.xml":MANIFEST,"app/src/main/res/layout/screen.xml":SECOND_LAYOUT,SECOND_PATH:SECOND_JAVA,
 "app/build.gradle":b'plugins { id "com.android.application" }\nandroid { namespace "pl.test.widget" compileSdk 35 defaultConfig { applicationId "pl.test.widget" minSdk 28 targetSdk 35 } }\ndependencies {}\n',
 "settings.gradle":b'rootProject.name = "QA"\ninclude(":app")\n'}
SECOND_EXPECTED=SECOND_JAVA.replace(b"submti_button",b"submit_button")
SECOND_GOAL="Po dodaniu przycisku Android nie kompiluje się, napraw to"
