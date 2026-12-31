"""Fixed synthetic native Android screen-transition project; never read user code."""
PACKAGE="pl.bob.qaactivity"
TARGET="AndroidManifest.xml"
OTHER="src/pl/bob/qaactivity/DetailsActivity.java"
CALLER="src/pl/bob/qaactivity/MainActivity.java"
FILES={
 TARGET:b'''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="pl.bob.qaactivity" android:versionCode="1" android:versionName="1.0">
    <uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35" />
    <application android:label="QA Screen" android:theme="@android:style/Theme.Material.Light.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
''',
 CALLER:b'''package pl.bob.qaactivity;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.content.ActivityNotFoundException;
import android.widget.Button;
import android.widget.TextView;
public class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        Button open = new Button(this);
        open.setText("OPEN DETAILS");
        open.setOnClickListener(v -> openDetails());
        setContentView(open);
    }
    private void openDetails() {
        try {
            startActivity(new Intent(this, DetailsActivity.class));
        } catch (ActivityNotFoundException e) {
            TextView detail = new TextView(this);
            detail.setText("ACTIVITY_NOT_FOUND");
            setContentView(detail);
        }
    }
}
''',
 OTHER:b'''package pl.bob.qaactivity;
import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;
public class DetailsActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        TextView detail = new TextView(this);
        detail.setText("DETAIL_SCREEN_OK");
        setContentView(detail);
    }
}
'''
}
EXPECTED=FILES[TARGET].replace(b'    </application>',b'        <activity android:name="pl.bob.qaactivity.DetailsActivity" android:exported="false" />\n    </application>')
ALT_PACKAGE="org.example.preview";ALT_TARGET="app/src/main/AndroidManifest.xml"
ALT_OTHER="app/src/main/java/org/example/preview/PreviewActivity.java";ALT_CALLER="app/src/main/java/org/example/preview/HomeActivity.java"
def adapt(b):
 return b.replace(b"pl.bob.qaactivity",b"org.example.preview").replace(b"MainActivity",b"HomeActivity").replace(b"DetailsActivity",b"PreviewActivity")
ALT={ALT_TARGET:adapt(FILES[TARGET]).replace(b"\n",b"\r\n"),ALT_CALLER:adapt(FILES[CALLER]).replace(b"new Intent(this,",b"new Intent(HomeActivity.this,"),ALT_OTHER:adapt(FILES[OTHER]),
     "app/build.gradle":b"plugins { id 'com.android.application' } android { namespace 'org.example.preview' compileSdk 35 defaultConfig { applicationId 'org.example.preview' minSdk 28 targetSdk 35 } }",
     "settings.gradle":b"include ':app'\n"}
ALT_EXPECTED=ALT[ALT_TARGET].replace(b'    </application>',b'        <activity android:name="org.example.preview.PreviewActivity" android:exported="false" />\r\n    </application>')
GOAL="W aplikacji Android po kliknięciu nie otwiera się drugi ekran, popraw to"
READ="Android nie przełącza ekranu po kliknięciu, tylko sprawdź"
