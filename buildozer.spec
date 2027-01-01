
[app]

title = K-AI
package.name = kai
package.domain = org.kaiapp

source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,kv,atlas

version = 1.0

requirements = python3,kivy,requests

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 24
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 0
