[app]
title = نرم افزار آزمایشگاه
package.name = moisturecalculator
package.domain = org.tilano
source.dir = .
source.include_exts = py,kv,png,jpg,ttf,txt
version = 1.0
requirements = python3,kivy,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[app:android]
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
