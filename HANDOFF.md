# YoutubeLocalProxy - handoff

Android app (NanoHTTPD, port 8080) that answers the InnerTube API for old YouTube Android apps and
fills it from other sources. Source: `app/src/main/java/com/viitube/proxy/`; hand-written protobuf
classes in `proto/` (never regenerate the whole directory with `tools/protoc_java.py`).
Per-change history: `CHANGELOG.md`. App/APK analysis: `tools/apk_check/`.

## STATE AT THIS HANDOFF (merge of the 7z tree and the own-channel zip)
Base = `YoutubeLocalProxy-main.7z` (new description behaviours, 17.03 library page). Merged in from
`YoutubeLocalProxy-source-own-channel-buttons.zip`: own-channel buttons and import/export. Then crash
fixes found from device logs. Nothing below was run on a device by this worker: **all of it is untested**.

### What was merged / changed (also in CHANGELOG.md)
1. **Own channel buttons (16.x/17.x)**: EDIT CHANNEL / MANAGE VIDEOS under the subscriber count, c4 header
   field 48 (repeated, each holds buttonRenderer ext 65153809, label field 5). New
   `proto/HeaderButtonProto.java`, `VideoListProto.C4Header.addButton`, used in `YoutubeiResponses.channel`.
   Apps older than 16 keep the 7z's old fields 21/22 (`channelHeaderButton`). Blue outline: style set in
   field 2 of the buttonRenderer via `HeaderButtonProto.BLUE_OUTLINE_STYLE = 7`. **7 is a guess** (enum values
   not in the repo or the extension table). If not blue-outlined try 1, 5, 6. Can be read from the APK
   with `tools/apk_check/dec2.py`.
2. **Import/export of sign-in data + settings**: `DataExport.java` (system file picker on 4.4+, path dialog
   below), Settings -> Data buttons (replaced the 7z's Downloads-only buttons), `Config.replaceAll`,
   `YouTubeAuth.reload`, `WRITE_EXTERNAL_STORAGE` (maxSdk 18). `CrashApplication`'s automatic sign-in
   backup (`YouTubeAuth.exportData`) from the 7z is kept.
3. **Client version detection** (`YoutubeiEndpoint`, client version helper): the user-agent fallback now only
   matches `youtube/<ver>` (it used to take the first number in any UA, e.g. "Mozilla/5.0"). Requests with
   no version reuse the last real version seen (`lastClientVersion`), else 17.03. Made while chasing a
   pivot-bar crash that turned out **not** to be the cause; harmless, kept.
4. **Account menu icons (17.x branch, "as 17.03 draws it")**: restored the zip's ids because the 7z's ids
   crashed the app with `Resources$NotFoundException #0x7f04085a` when tapping the header account icon:
   Premium 456, Purchases 4, Time watched 655, Help 513, YouTube Music 879, YouTube Kids 880
   (7z had 537/150/574/80/439/438). The 15.33 branch keeps the 7z ids. Not known which single icon was
   the bad one. Ids all exist in `tools/apk_check/yt17_03_38_icons.json`.
5. **Description panel close (X)**: `YoutubeiResponses` panel header gets the close button (header field 6,
   `ICON_CLOSE`), as in the zip. The same header code serves the comments panel.

6. **Create (+) pivot tab with test dropdowns**: see CHANGELOG. `createPivotItem` in `YoutubeiResponses`, three Spinners in
   Settings -> Layout (`SettingsActivity.dropdown`). They exist to test the user's assumptions
   (`assumptions.txt`): same tab type with empty/hidden label; large icon fills the tab; centered in the freed
   space; empty title required non-null on 16.02. Assumption 3 (centering) is app-side drawing and cannot be set by the proxy: it
   shows as the result of the label + icon choices. Reference data: `youtube_21_04_223_layout_only.zip` (21.04.223 guide: Home, Shorts, Create
   [FEuploads, pivot-creation], Subscriptions, You). This replaces the earlier note that the 7z never added the (+).
   Hides when `header_create` is on or signed out. **Untested**; record which combination looks right here.

7. **Request dump + Client Patcher**: proxy Settings -> Mod Menu "Protobuf dump support" / "Force dump" (see CHANGELOG; `/proxy/dump` lets the patcher switch them on). The clients are patched by a separate
   app, `YoutubeClientPatcher` (own source zip and HANDOFF): it rewrites the youtubei host strings in the client's dex to this proxy,
   re-signs and installs. Untested; see its HANDOFF for the dex string-order and cleartext risks.

### Own-channel cogwheel (16.x/17.x) - **HTTP 400 is DELIBERATE for now**
The signed-in account's own channel header gets a third entry in c4 header field 48 after EDIT CHANNEL /
MANAGE VIDEOS: an icon-only buttonRenderer (`HeaderButtonProto.icon`, icon 44 SETTINGS, navigationEndpoint
= browseEndpoint `FEchannel_settings`). `YoutubeiEndpoint.browse` answers that browse id with
**HTTP 400 on purpose** (placeholder until channel settings are built); do not "fix" the 400 or treat it as
a bug. Remove the branch (search `CHANNEL_SETTINGS_BROWSE_ID`) and build the real page when asked.
**Untested / placement unverified**: the target is the far right of the name / subscriber-count row, but the
button goes through field 48, which on 17.03 draws the outlined buttons under the name. If the gear shows
up there (or not at all) the correct c4 header field must be read from the 17.03.38 APK with `tools/apk_check`.

### Known gaps / next work
- **Description window layout on 17.03 is only partly matched.** Target (user screenshot): header
  "Description" + X; big bold title; three columns (number over grey label: Likes / Views / date); hashtag
  chips; description text. The proxy sends title, one stats line, description. The columns and chips use a
  renderer that is **not in the 17.03.38 extension table** (`yt17_03_38_extensions.tsv` only has
  slimVideoDescriptionRenderer 217570036). `YouTube_Vanced.apk` (17.03.38) was uploaded for this and
  **has not been analysed yet**: use `tools/apk_check/dec2.py` to find the real field layout, then build it.
- The pivot-bar crash ("item is null" in `PivotBar.b`, seen in older logs) was **not diagnosed**. The
  user says the zip does not have it. Differences in the 7z's pivot code: (+) item handling is now `createPivotItem` (item 6 above), added back from the zip; empty-title pivot item support. If it returns, diff
  `pivotBar` against the zip's version.
- Settings strings, the crash `fi.razerman.youtube.XSettingActivity` "non-zero containerViewId" is in the
  YouTube app, not the proxy.

### Build (this worker's recipe, no Gradle available)
Tools came from the user's `tools-gradle_1.zip` (android.jar, build-tools r33.0.2 in `android-13/`,
nanohttpd-2.3.1.jar, conscrypt-android-2.5.2.aar). Steps: `aapt2 compile --dir res`; `aapt2 link` with a
manifest copy that gets `package=com.viitube.proxy`, versionCode 8, versionName 0.5, uses-sdk 9/33,
`-A assets`, `--java gen`, `--rename-manifest-package net.truehosting.ytproxy` (the real applicationId);
`javac -g:none --release 8` over `src/main/java` + generated `R.java`; rename the `MethodParameters`
attribute name to a same-length dummy in every class (JDK 21 emits it on bridge methods and the old d8
crashes); `d8 --min-api 9` with android.jar as lib, adding nanohttpd and the aar's `classes.jar`; zip
`classes.dex` + `lib/<abi>/libconscrypt_jni.so` (from the aar `jni/`) into the linked apk; `zipalign -f 4`;
`apksigner` with `debug.keystore` (alias androiddebugkey, password android). Conscrypt desugaring warnings
are normal. Output: `YoutubeLocalProxy-0.5-debug.apk`.
Note: the source tree still has the user's Windows paths (`local.properties`, scripts) and the debug signing
config; `.idea` and `app/build` are not shipped.

### Activity page layout (latest change, untested)
Notifications are grouped into "Latest comments" / "More notifications" (see CHANGELOG). Still open: the
All/Mentions chip row (probably `feedFilterChipBarRenderer` 213380311 / `chipCloudRenderer` 90823135 with
`chipCloudChipRenderer` 91394224; field layout unread for 15.33) and an explicit empty-state page
(`messageRenderer` 58508690 / `iconMessageRenderer` 228344821 are candidates). Both need
`YouTube_Vanced15.apk` analysed with `tools/apk_check/dec2.py`; an empty inbox currently sends no sections.

### Invidious instance etiquette (latest change, untested)
`InvidiousLookup`: instance order is a fresh random shuffle per lookup (manual instance first, recently
failed instances last, 5 min cooldown), `RACE_WIDTH` 2, and `COMMUNITY_USER_AGENT` for notPipe.json,
`/api/v1/videos` and reads of non-YouTube stream hosts (`Mp4Mux.read`, `AudioWarmup`). `lastGood` was
removed. Still open from the report (not done): DASH is being phased out by YouTube, so a fallback
(yt2009/TypeType muxing, SABR), PO-token playback that removes the instance dependency, a GitHub
release check, and a Google login are the owner's roadmap items.

### Own private videos (latest change, untested)
Goal: the signed-in account can watch its own videos set to private. Changes: `PlayerLookup`
(`SIGNED_WEB_PROFILE`, `authTag()` on all player cache keys, extra signed WEB attempt in
`fetchPlaybackPlayer` when no usual client gave a stream), `InnertubeEndpoint.post` (signed web requests
send `X-YouTube-Bootstrap-Logged-In: true`), `PlaylistEndpoint.fetchPlaylist` and the `ChannelEndpoint`
uploads feed cache (keys carry sign-in state). The watch page (`next`), metadata and `UU` uploads playlist
already used the signed WEB context. **Risks, none verified**: (1) the WEB/MWEB answers may carry only
`signatureCipher` formats (the proxy cannot decipher `s=`) or throttled `n` links, in which case the
private video still has no 360p URL; check `adb logcat` for "No 360p stream" and the playability
reason. (2) Whether the 15.33/17.03 channel and Library lists show the private uploads depends on YouTube
returning them in `VLUU...` to the owner. (3) The app must be signed in (not `ANONYMOUS`) and the proxy
session must be that of the uploading channel (account switcher / `DATASYNC_ID`).

### 15.33.34 bottom bar (latest change, untested)
`pivotBar` returns `classicPivotBar()` for 15.33-15.49 (`AppVersion.hasClassicPivotBar()`): Home /
Explore / Subscriptions / Activity / Library, ids 406/292/408/355/410, fixed regardless of settings or
sign-in. Cause of the earlier launch crash: the 15.33.34 icon table (class `gdo`, 309 IconTypes, read
with androguard from `YouTube_Vanced15.apk`) has no drawable for 769 (SHORTS_OUTLINE, not even in its
enum) or 740 (CAMERA_REMIX); the app resolves a missing id to 0 and `getDrawable(0)` throws in `mpc.c`.
The client APK (`YouTube_Vanced15_fixed.apk`) also carries a guard + `VancedIconGuard` logcat lines (raw
icon id per tab, and "no drawable" warnings). If it still crashes, `adb logcat -s VancedIconGuard`
names the id. Not verified: which request originally carried the bad id (version misdetection, the swap
setting, or a Create dropdown icon were the candidates). "Own protobufs" was implemented as a separate
builder using the existing `AndroidGuideProto` classes; no new .proto/message classes were added.
Client patch for the settings crash ("non-zero containerViewId"): not in the proxy; fixed in the
client APKs by passing `com.google.android.youtube` to `Resources.getIdentifier`.

## Supported clients (see `AppVersion.java`)
- 12.45, 14.38, 15.33 to 15.49 (same protobuf). 16.01/16.02 and 17.03 are handled as one family:
  every gate is "this version or later" (`hasExplore`/`hasNativeDownload` 15.33, `hasShortsPivot`
  16.01, `hasAddPivot`/`hasNewPivotIcons`). Only 16.01, 16.02.35 and 17.03.38 were read; 17.04 to
  18.05 is assumed.
- Bottom bar: 15.33 Home/Explore/Subscriptions/(Notifications)/Library; 16.x/17.x Home/Shorts/+/
  Subscriptions/Library (the + only when signed in; id 734 CREATION_TAB_LARGE).

## Findings from the 16.01 and 17.03 apps (checked this round)
- **Watch metadata**: the old `slimVideoMetadataRenderer` (119167901) is gone in 16.x/17.x. The app reads
  a slimVideoMetadataSectionRenderer as its own section-list entry (field 216561405; 111078448 also
  exists in the item-section union but is not what the proxy uses). Entries each carry one renderer:
  information 218178449 (fields 1-3 title/collapsed/expanded subtitle), action bar 217811633
  (field 1 = buttons), owner 119170535, description 217570036 (f1 date line, f2 text). Section
  field 2 = video id. Implemented in `YoutubeiResponses` (slim section branch).
- **Pivot-bar icons**: 17.03 maps PIVOT_HOME 406, PIVOT_SUBSCRIPTIONS 408, PIVOT_LIBRARY 410,
  YOUTUBE_SHORTS_OUTLINE_24 769 and CREATION_TAB_LARGE 734 to outlined drawables unconditionally.
  16.01 draws the outlined versions (also Share 100, Create 405/740, Library-add 470) only when a
  client flag is on: field 590 (bool) of the message at field 131749530 of the stored cold config.
  The proxy now sends it as `coldConfigData` in `/youtubei/v1/config` (16.01+). **Unverified**: the
  user still saw filled icons; test with cleared app data and two launches, else get a first-launch log.
- The "+" size cannot be set by the proxy (icon id only).
- Obfuscated names differ per build; 17.03.38 extension table is in `tools/apk_check/`.

## Sign-in on 17.03 - NOT working (state at handoff)
The client patch (see below) asks the proxy for the account and a token:
`GET http://127.0.0.1:8080/proxy/account` (email, empty when signed out) and `/proxy/token`
(constant `proxy-youtube-token`), served by `ProxyLoginEndpoint` from `YouTubeAuth`'s cookie session.
Client side: `ldb.proxyAccounts()` builds an `Account(email, "com.mgoogle")`, `pep.a()` returns it,
`ldb.b(...)` returns a TokenData from `proxyToken`. Claimed working by the previous worker; it does
not. Likely causes, in order:
1. These helpers open an HTTP connection on whichever thread the app calls them from; on the main
   thread that throws NetworkOnMainThreadException, which the helper swallows, so the app sees no
   account. A fixed `classes3.dex` (StrictMode permitAll at the start of both helpers) is delivered
   with this handoff - **untested**.
2. The app may need more than an account and token (identity/gaia id, `account/accounts_list`,
   `get_account_menu`, guide with the account header). Nothing was logged to confirm; get
   `adb logcat` after tapping Sign in and look for `NetworkOnMainThread`, `Account`, `auth`, and the
   requests the proxy sees (its own log).
3. The proxy must be running and signed in (cookie session) before the client asks; the answers are
   not retried.

## Client patches (user signs APKs themselves)
- 17.03.38 (`com.vanced.android.youtube`): `spj` PRODUCTION host and `rlx` generate_204 -> localhost:8080,
  `rlx.ao(Uri)` true, `rix.m` no-op, `ldb.b` token hook, `pep.a` account hook. Manifest already
  allows cleartext to localhost. Files in earlier deliveries: dex patch zip, smali zip, `mod_youtube_for_proxy.bat`
  (Windows modder; detects the same methods by signature; never run on Windows).
- `YouTube_Vanced.apk` (17.03.38) uses the HTTP variant of the hooks above (classes3.dex/classes4.dex).
  `patch_apk.py`, `patch_1601.py`, `patch_inplace.py` in the repo are another worker's scripts (hard-coded
  Windows paths; 17.34.35 uses 127.0.0.1:8787 - not the 8080 the proxy listens on).

## Build recipe used in the latest delivery (no Gradle, JRE-only container)
No `javac` binary: `java -m jdk.compiler/com.sun.tools.javac.Main -g:none -source 8 -target 8
-bootclasspath android.jar:build-tools/core-lambda-stubs.jar` (`--release 8` is unavailable without
ct.sym; the lambda stubs are needed for `LambdaMetafactory`). Rest as in the recipe below / above.

## Build recipe used here (no Gradle)
javac -source 8 -target 8 with android.jar + nanohttpd-2.3.1 + aar `classes.jar`; rename
`MethodParameters` -> `XethodParameters` in the class files; d8 `--min-api 21` with the same jars;
put `classes.dex` into a copy of the prebuilt APK; zipalign; apksigner. Gradle build: see README.

## Open items
- 17.x/16.02 watch page: confirm the slim section renders (title, like/dislike row, channel, description).
- Outlined icons on 16.x (config flag above); watch-row Save/Create ids.
- Sign-in on 17.03 (above); notifications page; 17.04+ and 18.x untested.
- Upload (+) endpoint behaviour on 17.03.
- **Create button**: Configurable via proxy Settings -> Layout (`"Enable create button on header"`). When disabled (default), the `(+)` create button (`yt_outline_add_circle_black_36.png`, ID 734) sits on the bottom pivot bar. When enabled, it is removed from the pivot bar and re-added to the top header bar with the video camera icon (ID 141).
- **Library playlists header**: Configured in `SortMenuProto.MenuHeader` (`88941025`) with heading `"Playlists"` on field 4 (far left) and sort menu `"Recently added"` on field 3 (far right).
