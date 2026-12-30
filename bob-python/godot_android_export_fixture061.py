CFG=b'''[preset.0]
platform="Windows Desktop"
export_filter="all_resources"

[preset.0.options]
architectures/arm64-v8a=false

[preset.1]
platform="Android"
export_filter="all_resources"
runnable=true

[preset.1.options]
architectures/arm64-v8a=true
architectures/armeabi-v7a=false
architectures/x86_64=false
architectures/x86=false
gradle_build/use_gradle_build=true
package/unique_name="org.bob.fixture"
permissions/internet=true
version/code=61
keystore/release_password="SYNTHETIC_IGNORED_FIELD"
permissions/custom=[
 "test.example"
]

[preset.2]
platform="Android"
export_filter="scenes"
[preset.2.options]
architectures/arm64-v8a=false
architectures/armeabi-v7a=false
architectures/x86_64=false
architectures/x86=false
'''
BAD=CFG+b"architectures/arm64-v8a=true\n"
FILES={"project.godot":b'config_version=5\n[application]\nconfig/name="Fixture"\n',"export_presets.cfg":CFG}
