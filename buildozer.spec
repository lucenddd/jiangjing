[app]
title = 江景驿站·移动版
package.name = jiangjing
package.domain = org.jiangjing
source.dir = .
source.main = main.py
source.include_exts = py,png,jpg,jpeg
source.exclude_exts = spec,ico
version = 1.0
version.code = 1

icon.filename = android_icon_512.png
presplash.filename = android_icon_512.png
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 24 
android.ndk_api = 24 
android.sdk = 33
android.ndk = 25b
android.build_tools_version = 33.0.2
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

requirements = python3==3.11.9,hostpython3==3.11.9,kivy
log_level = 2

[buildozer]
log_level = 2
warn_on_root = 0
