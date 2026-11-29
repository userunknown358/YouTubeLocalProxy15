# Changelog

## Unreleased
- **Activity / Notifications page layout (15.33)**: `YoutubeiResponses.notificationList` now has the two
  sections of the app's own page: "Latest comments" (new top-level comments on the account's videos: the
  notification link carries `lc=<id>` with no dot, parsed into `Notification.commentId`) and "More
  notifications" (replies, likes, uploads, everything else), instead of Today / This week groups. Cache key
  `_v4`. **Not done (needs the 15.33 app's field layouts, YouTube_Vanced15.apk was not available)**: the
  "All / Mentions" chips and the empty-state page (bell, "Here you'll find notifications", "Subscribe to
  your favorite channels..."). **Built, not run.**
- **Gentler on Invidious instances** (after a report that the proxy got instances of the list banned by
  YouTube): (1) `InvidiousLookup.instances` no longer walks the list in its fixed order or pins the last
  instance that worked; the list is shuffled for every lookup (a manually entered instance still goes
  first, it is the person's own choice), and an instance that errored rests for 5 minutes. (2) The race
  asks 2 instances at a time instead of 3. (3) The list download, the Invidious API calls and the
  muxer/warm-up reads of instance streams now say `YoutubeLocalProxy/0.5 (https://github.com/Basket5125/YoutubeLocalProxy)`
  instead of the Firefox 102 / browser User-Agent; YouTube's own hosts (googlevideo.com, youtube.com)
  and the InnerTube requests keep their browser identity. **Built, not run.** Change the repository URL in
  `InvidiousLookup.COMMUNITY_USER_AGENT` if the project lives elsewhere.
- **Own private videos play when signed in**: a video the signed-in account uploaded and set to private
  is only answered to a signed request. `PlayerLookup.fetchPlaybackPlayer` now makes one extra attempt
  with a browser (WEB) client profile (`SIGNED_WEB_PROFILE`) when the proxy holds a session and none of the
  usual clients returned a stream; `InnertubeEndpoint.post` signs it (cookies + SAPISIDHASH) and now sends
  `X-YouTube-Bootstrap-Logged-In: true` on signed web requests (was always `false`). Player answers
  (`PlayerLookup`), playlist loads (`PlaylistEndpoint.fetchPlaylist`, which serves the `UU` uploads list
  where the owner sees private uploads) and the uploads feed disk cache (`ChannelEndpoint`) are now keyed
  by sign-in state, so a LOGIN_REQUIRED answer or a public-only list cached while signed out is not reused
  after signing in. Another account's private video stays unavailable (YouTube decides).
  **Built, not run on a device or against YouTube** (no network in the build environment).
- **Own-channel cogwheel (16.x/17.x)**: icon-only settings button added to the own channel header
  (`HeaderButtonProto.icon`, c4 field 48). It opens browse id `FEchannel_settings`, which the proxy answers
  with HTTP 400 **deliberately** for now (see HANDOFF). Placement on the far right is unverified.
- **15.33.34 account menu icons + Activity routing** (read from `YouTube_Vanced15.apk`: IconType enum
  `aypn`, drawable table `gdo`, resources.arsc). "Time watched" used 574 (INSERT_CHART), which has no
  drawable in 15.33.34 (blank); "Get YouTube TV" used 473 (TV = big blue `quantum_ic_tv_googblue_48`);
  "Get YouTube Premium" used 456 (YOUTUBE_RED_LOGO_SHORT = the `ytr_wordmark_header` wordmark image).
  Now 149 ASSESSMENT (bar chart), 369 UNPLUGGED_LOGO (`ic_youtube_u`, the YouTube TV logo) and
  437 YOUTUBE_ROUND (round YouTube logo). The 16.x/17.x menu ids are unchanged. The Activity page is now
  matched case-insensitively (`YoutubeiEndpoint.isNotificationsId`): FEnotifications_inbox,
  FEnotifications, FENotifications and FEactivity (the 15.33 app special-cases both
  FEactivity and FEnotifications_inbox) all return the notifications inbox; resolve_url too.
  **Untested on a device**; if an icon looks off, pick another id from the 15.33 table.
- **15.33.34 bottom bar (crash fix + own layout)**: 15.33 to 15.49 now get a dedicated guide
  pivot bar (`YoutubeiResponses.classicPivotBar`, selected by `AppVersion.hasClassicPivotBar()`):
  Home, Explore, Subscriptions, Activity (FEnotifications_inbox), Library, with icon types 406, 292,
  408, 355, 410 only. It ignores `new_layout`, `swap_shorts_explore`, `header_create`, the Create
  dropdowns and the sign-in state. Why: the shared builder could send Shorts (769) or Create
  (740/734/custom) to a 15.33 client; 15.33.34's icon table (`gdo`) has no drawable for 769 or 740, so
  the pivot bar crashed on launch with `Resources$NotFoundException: Resource ID #0x0`
  (`mpc.c` -> `alk.a`). 16.01+ is unchanged. **Untested on a device.**
- **Watch-page comments**: reply continuations are captured across classic and view-model thread
  shapes, including recovery when a cached watch response is opened after a proxy restart.
  Newest-first results are ordered chronologically, and comment-response cache keys are versioned
  so older no-op sort responses are not reused. Reply continuations now use the same WATCH screen
  and video URL context as the parent comment request, fixing YouTube's `FAILED_PRECONDITION`
  rejection. The replies panel now matches the client's "All replies" layout with the parent
  comment and an "Add a public reply..." composer before the reply list. Like toggles only send a
  real unlike action when YouTube supplied one; they never substitute another like for it.
- **16.01.XX–17.49 watch page metadata (like/dislike row missing, only the player)**: the
  information, action bar, channel and description renderers are now sent as one
  `slimVideoMetadataSectionRenderer` (field 216561405) directly in the section list, the way the
  16.02.35 app builds it for its own placeholder and offline watch pages. They were sent inside an
  item section before, where the client has no field for them and drops them. 15.33 and earlier
  clients keep their current response.
- **15.33.34 new-layout icons**: the pivot bar uses PIVOT_HOME, PIVOT_SUBSCRIPTIONS and the newer
  Library icon. The top bar uses the outlined NOTIFICATIONS bell rather than TAB_INBOX and retains
  Search and the account avatar. Cast is only sent to 16.01+ clients because 15.33 has no drawable
  mapping for CAST_ICON 242; sending it caused a `Resources$NotFoundException` while opening the
  watch page.
- **16.02 new-layout startup**: the top bar no longer sends CAST_ICON or NOTIFICATIONS. The
  16.02 drawable resolver has no resources for either icon, and resolving them as menu buttons
  crashes the app with `Resources$NotFoundException`; Search and the account avatar remain.
- **15.33.34 watch page comments**: the collapsed preview limits the top-comment snippet to 44
  Unicode code points to keep the entry compact; the expanded comments panel is unchanged.
- **Library page, 14.38 and 15.33+**: the Recent shelf stays a sideways carousel (`horizontalListRenderer`, `51431404`) of vertical cards (thumbnail above the title, red progress bar), up to 10 videos (`RECENT_SHELF_SIZE`; History opens the rest). History / Your videos / Purchases / Watch later stay a group of their own, apart from the Playlists section (own divider, own section-list entry). **14.38 to 15.32 now get this Library too** (`AppVersion.hasNativeLibrary()` starts at 14.38, was 15.33), signed in; signed out keeps the old link page. The card size is the app's own. Unverified on device.
- **Library page (15.33+ layout)** (superseded by the entry above): the Recent shelf was a `horizontalListRenderer` (`51431404`) carousel of large cards. The Library groups (Recent / History..Watch later / Playlists) are separate entries of the section list so the app can draw its divider between them.
- **YouTube 16.02 to 18.05 are handled as one family.** Checked against the 17.03.38 app: all IconType ids the proxy uses (TAB_SHORTS 776, VIDEO_LIBRARY_WHITE 483, CREATION_TAB_LARGE 734, CAMERA_REMIX 740, TAB_INBOX 534, ...) have the same values, and 58 of the 60 renderer/endpoint field numbers in the `.proto` files exist in it. Not found in 17.03.38: `guideSection` 46887524 and `entry` 50982577 (guide). Every version gate is "this version or later", so 17.x and 18.x use the 16.01 screens; `AppVersion.inKnownRange()` is 15.33 to 18.05 and newer apps log a note. Only 16.02.35 and 17.03.38 were read, so 17.04 to 18.05 is assumed, not tested. The checks and the full 17.03.38 extension table are in `tools/apk_check/`.
- **16.01 to 17.39 bottom bar**: Home, Shorts, + (signed in, `CREATION_TAB_LARGE` 734), Subscriptions, Library, with the 16.x icons (Library `VIDEO_LIBRARY_WHITE` 483, Shorts `TAB_SHORTS` 776) read from the 16.02.35 icon table. The app keeps the guide on disk, so the bar changes from the second launch. Unverified on device. Watch page 16.x: button row Like, Dislike, Share, Create (`CAMERA_REMIX` 740), Download (the app's offline button), Save; Create has no action yet. Signed out on 14.38+: the header shows a guest avatar (grey silhouette) whose menu is the account list (`Accounts` -> account picker), not the signed-in account menu.
  The signed-in + pivot includes an explicit empty title; 16.02's pivot item constructor requires a non-null title even though the tab is icon-only.

- **15.33.34 Library page redone to match the app's own** (signed in): a **Recent** shelf of the
  latest watched videos (cards with duration, title, channel and a red progress bar), then
  **History**, **Your videos**, **Purchases** and **Watch later** (with "N unwatched videos"), then
  **Playlists** with a "Recently added" sort menu (Recently added / A-Z), **New playlist**, **Liked
  videos** and the account's playlists. Watch later moved out of the Playlists section, as in the app.
  History opens a new `FEhistory` list (the account's watch history); Your videos opens the account's
  channel; Purchases opens the Paid memberships page. Older apps keep their Library.
  - Watch history comes from youtube.com's `FEhistory` (`InnertubeEndpoint.watchHistory`, kept 5
    minutes); `Video.percentWatched` is read from `percentDurationWatched` / `startPercent`.
  - The progress bar is painted into the thumbnail by the proxy (`/proxy/thumb/ID_PERCENT.jpg`,
    `WatchedThumbEndpoint`, cached on disk): the app's card has no progress field this proxy could name.
  - The History / Your videos / Purchases icons are drawn by the proxy too (`/proxy/icon/history.png`,
    `videos.png`, `purchases.png`), because their IconType numbers in the 15.33 icon table were not looked up.
  - Not done: the three-dot menu on the Recent cards. Unverified on device (compiled only against stubs).

- **YouTube 15.33.34 is supported.** The proxy now keeps the app's major.minor per request
  (`AppVersion`). For 15.33 and later the bottom bar, drawer and Library/Subscriptions/Account
  links show **Explore** instead of Trending (`FEexplore`, served the same chart and category bar),
  and the watch page's **Download** button is the app's own offline button (a flagged slim button
  plus the offline button in the player answer's playability status).
- **Sign-in for 14.38 and 15.33**: the account list, identity token and top bar answers used for
  12.45 apply from version 12 on, and their layouts were checked against the 15.33.34 app.

## 0.41 - 2026-11-02

- **A list of Invidious instances** can be set in Settings -> Playback: a link to a JSON list (its
  `invidious` field), with `http://144.31.189.129/notPipe.json` filled in by default. For playback,
  muxing and audio the proxy tries the instances one after another - the one that last worked first,
  then the manually entered one, then the list - and skips any that does not answer in time or
  returns an error, so a dead instance no longer stops a video or a song from playing. Links an
  instance gives relative to itself are made absolute so they open.

## 0.4 - 2026-11-01

- **The old Google Play Music app plays again**, backed by YouTube Music. A separate **Play Music
  API** switch turns it on; the app (patched to reach this proxy) searches, browses Explore and
  plays, with the account token ignored so any signed-in account gets through.
- **Search and Explore come from YouTube Music**, not plain YouTube, so a result carries its real
  title, artist, album and square album art instead of a video thumbnail and an "official video"
  title.
- **The first play waits less.** The audio of the top search result is built ahead of the tap,
  the whole file is fetched once and remuxed from memory into the classic MP4 the old player can
  prepare, and a repeated request for the same track reuses that build.
- **Audio quality** is chosen in Settings -> Playback (high, normal or low); it sets the bitrate
  served for music and for background and audio-only play.
- The playback links of an Invidious instance are now fetched at the same time as YouTube's own
  answer instead of after it, the request log keeps 8 KB of a body instead of 48 KB, and the
  connection pool is large enough for the lookups a feed fans out to - so a video starts and a
  feed arrives sooner.
- **One screen and a Settings screen.** The app now shows the proxy switch and a way to its
  settings; the settings open as a list of categories - Playback, Watch page, Data, Storage - each of them a
  page of its own, and every category and every option says what it is for.
- **Less memory, fewer crashes on old phones.** How many lookups run at once and how many
  answers are kept are now read from the heap the phone gives the app, the proxy lets go of
  everything it holds when Android says it is short of memory, reading pages ahead can no longer
  hold up a request, and the answers kept on disk are written as bytes instead of base64 text.

- **Playlists play on.** A video opened from a playlist now comes with the whole queue, so the
  apps from version 12 show the list above the related videos, jump to an entry when it is
  tapped, and start the next one when a video ends.
- **Playing the next video by itself**, inside a playlist and, outside one, the first related
  video. It is turned on and off with the app's own **Autoplay** switch, in the "Up next" line
  above the related videos, which the apps from version 11 get.
- The buttons that step forwards and backwards beside the play button now appear only while a
  playlist is being played, as they do on YouTube.
- The apps from **version 14** get a **Download** button in the row under a video.
- The **home feed follows what has been searched for**: after three searches it is built out of
  them, the video last opened and the chart together, instead of the chart alone. What it is
  built from stays on the phone and **Clear cache** forgets it.
- **Select in app** no longer needs an Invidious instance: minting the token unlocks it too, the
  apps then get every quality YouTube has for a video, and the one chosen there is muxed out of
  YouTube's own streams instead of falling back to 360p.
- **A proof-of-origin token**, minted on the phone from Android 6 on: YouTube's own program is
  run in a hidden WebView and the token it mints goes with the player and media requests, which
  is what the server wants before it serves more than the first minute of a video.
- **Subtitles** can be turned off in Settings -> Watch page; a video no longer crashes the app
  from version 12 when it starts (the tracks were sent without the audio track they belong to).
- The Community tab loads ten posts instead of twenty and their pictures at the size the apps
  draw them, which is what made that tab crawl, and the proxy keeps its request threads between
  requests instead of starting one per connection.
- **Subtitles.** The player answer now carries the tracks of a video and they are served from
  the proxy at `/api/timedtext`, turned from what YouTube answers with today into the transcript
  these apps read; the same tracks are also served as the GData caption feed.
- A **Community tab** on channel pages for the apps from version 11: the posts of the channel,
  with their pictures, drawn by the view those apps use for comments.
- The comments scroll on for as long as YouTube has them, and reaching them no longer makes the
  phone stutter: pages are read from where the last one stopped instead of from the beginning,
  and the next page is read while the one on screen is being looked at.
- **Comments are on by default** and sit at the end of the watch page, under a "Comments" line of
  their own. The related videos then stay at one page: scrolling to the bottom of a video now
  arrives at the comments and goes on through them instead of loading more related videos.

## 0.3 - 2026-10-20

The release that serves the 2017 YouTube apps. Those apps (version 12 and up)
already understood most of what this proxy sent, but had no view for it, so
their screens stayed empty; they now get the pages they were written for.

### The 2017 apps (YouTube 12 and up)

- The classic **bottom bar** - Home, Trending, Library, Account - instead of the
  tab strip above the feed. It comes from the guide answer, so it appears on the
  next start of the app.
- A **watch page** with the title, the view count, the upload date, the
  description that opens, and the channel with its picture and a **SUBSCRIBE**
  button. The collapsed line shows the short subscriber count (390K), the
  expanded one the full number.
- **Home feed cards** as the app's own: a wide thumbnail, the title, the channel,
  views and age on a lighter line under it, and the channel picture beside them.
- **Comments** under the video, off by default - **Show comments** in the
  settings turns them on. Twenty per page, and the next ones load on scrolling.
- **Share** on the watch page opens the system share sheet with the video link.

### Lists that do not end

- **Search results, channel uploads and related videos** load the next page when
  the list is scrolled to its end, instead of stopping after the first twenty.
- **Search** answers with channels and playlists next to the videos.

### Playback

- An **Invidious instance** can be entered in the settings. With one set, the
  playback links come from it, which gives 720p with sound in a single file -
  the instance's links keep working past the first minute, which YouTube's own
  no longer do. Without an instance nothing changes.
- **Select in app**, a new playback format available while an instance is
  entered: the player answer lists every quality the video has (144p to 1080p)
  and the choice is made in the app's own quality menu. 360p comes straight from
  YouTube, the higher qualities are muxed by the proxy.
- The **original audio track** is used. A video with dubs lists one stream per
  language and the answer does not name them, so a Polish video used to play
  with its English AI dub.
- **Playing in the background** works again: the answer now carries the sound of
  the video as an adaptive stream, with the ranges and the length the background
  player needs. The apps used to stop at the lock screen with "No streaming data
  available for background playback" or "Audio not supported/available".

### Settings and speed

- A **Clear cache** button: it forgets the feeds, videos and search results kept
  on the phone, and keeps the settings. The settings screen scrolls, so the
  buttons at its bottom can be reached on a small screen.
- Answers are built from fewer lookups and cached in memory, feeds carry the
  channel pictures they already contain instead of asking for them one by one,
  and requests that cannot be read are answered instead of failing with HTTP 400.

## 0.21 and earlier

See the commit history: the protobuf Innertube API for the 2015-2016 apps,
HTTPS on rooted devices, playlists, Shorts in uploads, the activity feed,
search paging and the live Most Popular feed.

## 15.33.34 (follow-up)
- Watch page (15.33.34 only): the comments section sits directly under the channel / subscribe row, above the related videos.
- Bottom bar (15.33.34 only): Notifications tab (FEnotifications_inbox, bell icon) between Subscriptions and Library; served from the account's notification menu.
- `/generate_204` answers 204 (the patched app's connectivity check).
- Watch page (15.33.34 only): the subscribe button is sent with style 1 (SubContents field 6), so the app draws no mark in front of the label.
- Watch page (15.33.34 only): the SUBSCRIBE label is sent red (text run field 8 = 0xFFCC0000); SUBSCRIBED stays grey.
- No subscribe button on the signed-in account's own channel: channel page and watch page (slim and older owner rows). The own channel id is looked up before the page is built.

- 15.33.34: account menu restyled (Your channel/Add account; Premium/Purchases/Time watched/Your data; Settings/Help; Music/Kids). No Incognito/footer/Sign out (no endpoint found). Notifications tab unchanged (generic list).
- 15.33.34 comments: collapsed box (count + top comment or "Add a comment") opens the app panel (sort, new comment, threads, replies panel); comment/create_comment forwarded. Unverified on device.
- 15.33.34 account page redone to match the current app: toolbar title "Account", header with name / email / blue "Manage your Google Account", group 1 (Your channel, YouTube Studio, Time watched, Get YouTube Premium, Paid memberships, Switch account, Your data in YouTube), group 2 (Settings, Help & feedback), and the Privacy Policy / Terms of Service footer. Field numbers read from the 15.33.34 dex. No "Turn on Incognito" yet: the app has the feature but no menu endpoint for it was found. Unverified on device (not compiled here).

## 17.03 own channel buttons
- Channel page of the signed-in account's own channel (16.x and 17.x apps): EDIT CHANNEL and MANAGE VIDEOS buttons under the subscriber count, in place of the hidden SUBSCRIBE button, now with the blue outline (buttonRenderer style, `HeaderButtonProto.BLUE_OUTLINE_STYLE`). Sent in field 48 of the c4 header (repeated, each holding one buttonRenderer, extension 65153809, label in field 5). New `proto/HeaderButtonProto.java`, `C4Header.addButton`, used in `YoutubeiResponses.channel`. Apps older than 16 keep the previous fields 21/22.
- **Unverified on a device**: the style value is a guess. If the buttons are not blue-outlined, change the constant (try 1, 5, 6, 7).

## Import / export of sign-in data and settings
- Settings -> Data: "Export sign-in data and settings" and "Import sign-in data and settings" now write/read one file (`DataExport.java`) through the system file picker (Android 4.4+; older phones ask for a path). Import replaces the saved sign-in and the app settings (`Config.replaceAll`, `YouTubeAuth.reload`). Replaces the old Downloads-only sign-in backup buttons. The file holds the login cookies: keep it private.

## Create (+) tab on the pivot bar, with test dropdowns
- `YoutubeiResponses.createPivotItem(config)`: the Create tab is back in the 16.x/17.x bottom bar (signed in, header create off) between Shorts and Subscriptions. In the 16.01 style bar it replaces Explore.
- Settings -> Layout: three dropdowns, one per assumption about how the app draws the tab (`create_label`, `create_icon`, `create_dest`): label (empty text / no title field / one space / "Create"), icon (734 CREATION_TAB_LARGE default, 730, 405, 650, 732, 300, 295), destination (FEupload + upload flag [default, old behaviour] / FEuploads / FEuploads + flag / FEuploads with pivot id `pivot-creation` as YouTube 21.04.223 sends). Defaults equal the old zip behaviour. **None of it tested on a device**; the app needs to refresh its cached guide (clear data or two launches) to show a change.

## Request dump
- Settings -> Data -> "Dump client requests (protobuf)" (`dump_protobufs`): `YoutubeiEndpoint.dumpRequest` saves each request body to `Android/data/<package>/files/dump/<time>_<mode>_<path>.pb` with the headers (authorization/cookie hidden) in a `.txt`. Untested. Used with the separate Client Patcher app (`YoutubeClientPatcher-source.zip`).

## Mod Menu (dump)
- Settings -> new "Mod Menu" page: "Protobuf dump support" (`dump_protobufs`, moved from Data) and "Force dump" (`dump_force`): also saves requests to paths the proxy answers 404 (`ProxyServer.serve`). New `ProxyDumpEndpoint` (`/proxy/dump?on=&force=`, loopback only) so the Client Patcher can switch them on. Untested.
