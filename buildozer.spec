[app]
title = Wiki Article
package.name = wikiarticle
package.domain = com.amitkumarjha
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
version = 1.0.0
requirements = python3,kivy==2.3.2,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False
android.private_storage = True

[buildozer]
log_level = 2
warn_on_root = 1
