[app]
title = Craftpainting
package.name = craftpainting
package.domain = org.craftpainting
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,txt
version = 0.1.0
requirements = python3,kivy,pillow,plyer,pyjnius
orientation = portrait
fullscreen = 0

android.permissions = READ_MEDIA_IMAGES,READ_EXTERNAL_STORAGE
android.api = 34
android.skip_update = 0
android.minapi = 24
android.ndk = 27c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
