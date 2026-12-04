# Z-MORE branding

The supplied artwork is preserved in logoZmore.svg, logoZmore-Text.svg and logo-zeekrW.svg.

| Surface | Artwork |
| --- | --- |
| Phone launcher / adaptive icon / themed monochrome icon | logo-zeekrW.svg; dark artwork on white, separate monochrome resource |
| Wear OS launcher | Symbol only |
| Header badge / status-bar notification icon | Symbol only |
| First-run welcome, Classic and Studio | Supplied symbol + wordmark |
| Header text, app label, widgets and notification copy | Z-MORE |

The phone launcher preserves the supplied dark paths and grey open polyline on a white background. Wear keeps the white Z-MORE symbol on dark green. The welcome lockup follows the current theme text color. Adaptive foreground artwork has padding for round masks.

Generated Android resources:
- app/src/main/res/drawable/ic_launcher_foreground.xml
- app/src/main/res/drawable/ic_launcher_monochrome.xml
- wear/src/main/res/drawable/ic_launcher_foreground.xml
- core/src/main/res/drawable/ic_logo.xml
- core/src/main/res/drawable/z_more_wordmark.xml

Regenerate vectors with tools/generate_branding.py, and the illustrative preview with tools/preview_branding.py. branding-preview.html and phone-launcher-preview.svg show current asset placement rather than a running Android screen. branding-before-phone-icon.png records the earlier icon before logo-zeekrW.svg was selected.

Visible brand strings were updated across app/core/wear language resources. The About text retains the MIT upstream credit. Diagnostic log text identifies the original OpenZeekr maintainers because its encryption key is unchanged.

Validation: AAPT2 compiled app, core and wear resources successfully, including Thai translations and the new phone icon. A full Gradle APK build has not been run. The Location navigation item remains hidden; location-related service logic is unchanged. See CHANGE-NOTE-TH.md for current checks and limitations.

