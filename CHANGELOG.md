## 5.3.1
- Updated pytest-homeassistant for tests
- Allowed icalendar version 7
- Fixed #111, all day events that last more than one day, or that fall on a clock change, are now treated as all day events by the rie parser.  They no longer show up when include_all_day is not set, thanks @Anandkasoju!

## 5.3.0 2026/12/28
- Migrated to the new pytest-homeassistant package, thanks, @balloobot!
- Updated some internal configuration to better allow unsetting options
- Updated dependencies
- Updated tooling

## 5.2.1 2026/09/25
- Fixed year offsets in URL templates being ignored without a month offset, thanks @bensynapse!
- Updated bare `except:` clauses so that task cancellation is no longer swallowed and logged as a parse or download error, thanks @AmSach!
- Updated dependencies

### NOTE
The ICS parser is now deprecatd, and will be removed when it either cannot be used at all, or its requirements interfere too much with HA itself or other integrations.  ICS has recently received a minor update, but the pre-release that included some important fixes hasn't been fully released, in more than 3 years.  You can continue to use it, but eventually, it won't work anymore. :(

## !!! IMPORTANT NOTE !!!
Because https://www.home-assistant.io/integrations/remote_calendar now exists, this project will eventually close.  I may or may not add some of the features that project is missing.  This project will stick around for at least a couple more releases, since I know some people will be unable to use the Remote Calendar integration due to its current limitations.  If anyone thinks it's worth keeping this project going even after Remote Calendar gets close to feature parity, I'm willing to transfer ownership.  I just have no desire to work on a project that's duplicating something else that exists.

## 5.2.0 2026/05/28
- Fixed #222 and #161 This is a major update to allow reconfiguring calendars (finally!)

## 5.1.8 2026/03/10
- Fixed #263, thanks @gieljnssns!

## 5.1.7 2026/02/24
- Fixed #259, thanks @Sarker3, @Pingfragger, and @kurtnern84!
- Fixed #260, thanks @Sarker3, @Pingfragger, and @kurtnern84!

## 5.1.6 2025/12/30
- Fixed #244

### NOTE
The fix for #244 needs more testing, but I think it's working.  Please do not open a new issue, instead, re-open issue #244 if this doesn't work for you.

## 5.1.5 2025/06/18
- Fixed #252

## 5.1.4 2025/06/10
- Added Spanish translation, thanks @cvc90!
- Added ability to use offsets in URL templates (fixed #239)
- Fixed  #237
- Fixed #247 Thanks for the fix, @gieljnssns!
- Internal updates and improvements that don't affect the functionality

## 5.1.3 2025/02/13
- Updated recurring_ical_events to latest for bug fixes and to prevent 2.5.0 from being used. Big thanks to @ccMatrix, @cookie050, and the many others who reported the problem and determined the correct fix!
- Updated dependencies for tests.
- Issue #191 should also be fixed, thanks to @niccokunzmann for the updates in recurring_ical_events.

## 5.1.2 2025/01/30
- Updated httpx_auth version for HA 2025.2.0b0 and later, thanks, @TheZoker and @gieljnssns!

## 5.1.1 2025/01/20
- Added Brazilian Portuguese translation, thanks @opastorello!
- Fixed #116. webcal:// prefix will be silently replaced with https://
- Fixed #133 (and #169 and #211). Configuration should now detect if the URL was already encoded, and if so, avoid encoding it again.

## 5.1.0 2024/12/18
- Fixed #125 You can now configure a default summary for events that don't have a summary in the calendar.
- Fixed #200
- Fixed #205

## !!! WARNING !!!
This may introduce a regression on issue #117.  If that was a problem for you, please re-open the issue if it recurs with this release.

## 5.0.6-beta2 2024/12/13
- Second BETA fix for issue 200
- BETA fix for issue 200??

## !!! WARNING !!!
Please do not use this beta release at this time, unless franc6 has asked you to, things might break badly.

## 5.0.6-beta1 2024/12/13
- BETA fix for issue 200??

## !!! WARNING !!!
Please do not use this beta release at this time, unless franc6 has asked you to, things might break badly.

## 5.0.5 2024/12/12
- Fixed #166/#139/#183  Thanks to everyone who contributed questions and comments!
- Possibly fixed #194. Updated dependencies based on comments for #194 Thanks @gaetanars, @tardich, and @wrichter for the research!
- Partial fix for #125 -- events with no summary will for now receive a summary of "No title".  A future release should make this configurable.  Thanks @jonasglass and @maxhamilius!
- More unit tests

## 5.0.5-beta1 2024/12/11
- Fixed #166
- Possibly fixed #194. Updated dependencies based on comments for #194 Thanks @gaetanars, @tardich, and @wrichter for the research!
- More unit tests

## !!! WARNING !!!
Please do not use this beta release at this time, unless franc6 has asked you to,
things might break badly.

## 5.0.4 2024/10/10
- Fixed #170
- Fixed #172
- Added more unit tests
- Updated dependencies in manifest.json
- Updated dependencies to include some this project does not directly use, to see if it fixes #174.

## 5.0.3 2025/09/15
- Fixed #165
- Fixed #166
- Updated dependencies in manifest.json

## 5.0.2 2025/09/11
- Fixed #149 again
- Fixed #158
- Added translations for German (thanks, @mbenecke) and French (thanks, @odouville).

### Translator notes
Sorry everyone!  I added two new strings for this release, which breaks the lovely translations for that.  They're just error messages, so if you're all perfect, then you won't notice. :)

## 5.0.1 2024/09/11
- Fixed #149 Thanks, @jpbede!
- Added German Translation by @mbenecke
- Fixed #148
- Fixed #151 Thanks to everyone who reported details on this one!

### Breaking Change
If you installed 5.0.0, you'll probably need to re-enable the YAML configuration, remove all entities from ICS Calendar (note: this might mean going to Settings | Devices & entities | Entities, and filtering for "calendar.") and then restart HA.  You can then disable your YAML configuration again.

## 5.0.0 2024/09/10
- Fixed #117 Made sure the global download lock blocks and ensures min_update_time. (@agroszer)
- Add UI configuration support
- Fixed #89
- Fixed #126
- Fixed #140
- Fixed #144

### IMPORTANT
Do **NOT** update to this version from version 3.2.0 or older! Update to versoin 4.0.0 and follow the instructions at [UpgradeTo4.0AndLater.md](https://github.com/franc6/ics_calendar/blob/releases/UpgradeTo4 **first**!

UI configuration is now supported, and configuration via YAML is now deprecated. After installing this update, and after restarting Home Assistant, please remove your existing YAML configuration for ICS calendar. **Your existing configuration has been imported!** Failure to remove the entries doesn't hurt anything, but will cause additional log entries about it.

In a future release, YAML configuration support will be removed entirely, so please be sure to update before that happens, or you will lose your existing configuration.

### HELP WANTED
Since there are now some UI components, it'd be nice to have them in more than just English, and you probably don't want me doing the translations.  Please open PRs with translation files if you know how.  Thanks!

## 4.2.0 2024/01/15
- Add timeout feature.  Thanks to @iamjackg!
- Fixed #117

## 4.1.0 2023/11/07
- Add feature for #107

## 4.0.1 2023/10/24
- Attempt to give an error message for missing configuration

## 4.0.0 2023/10/17
- Change to be a component, since HA doesn't seem likely to allow UI configuration of the calendar component. :(
### Breaking Change
You must update your YAML configuration with this update.  This integration is no longer a platform for the calendar component.  Instead, it's a component on its own that provides calendars.  Please see [UpgradeTo4.0AndLater.md](https://github.com/franc6/ics_calendar/blob/releases/UpgradeTo4.0AndLater.md) for more information on upgrading.  Please read that carefully before upgrading to this version!

## 3.2.0 2023/09/19
- Added new option, accept_header to allow setting an Accept header for misconfigured servers.
- Updated dependencies

## 3.1.8 2023/08/23
- Fixed #90
- Fixed #92

### Breaking Change
- Updated to require HA 2023.6.  This release requires python 3.11, which is also required by HA 2023.6 and later, so that's the new minimum.

## 3.1.7 2023/02/07
- Fixed #76/#85
- Fixed #77; you can now use {year} and {month} in your URLs to get the current 4 digit year and 2 digit month.
- Fixed #78; you can now specify an offset in hours if your calendar entries have the wrong time zone.

## 3.1.6 2022/12/12
- Handle UTF-8 BOM in calendar data.
- Properly decode UTF-16 calendar data.

## 3.1.5 2022/11/01
- Handle gzip-encoded responses for servers that incorrectly return gzip'd data.  Thanks to @omnigrok for finding the problem and suggesting a fix!

## 3.1.4 2022/10/17
- Fixed a problem with using authentication with multiple calendars.  Thanks to @Romkabouter for finding the problem and suggesting a fix!

## 3.1.3 2022/10/04
- Refactored code for comparing events when getting current event.  This is now consistent between parsers.  Please report problems if short-duration events don't trigger your automations!
- Fixed #64
- Updated dependencies

## 3.1.2 2022/08/16
- Fixed filter bug for events without a description (thanks to jberrenberg for @identifying and fixing it)
- Please note ICS Calendar is now in the default store for HACS!  You don't need to do anything.

## 3.1.1 2022/08/02
### This release is to correct 3.1.0, which should have required HA 2022.7!
- Added new exclude/include filters (See README.md)
- Added new user_agent option
### Breaking Changes!
- As previously noted, "includeAllDay" was deprecated with v2.9.0.  This version removes support for it. Please use "include_all_day" instead!
- Python 3.10 is now required!
- HA 2022.7 is now required!

## 3.1.0 2022/07/22
- Added new exclude/include filters (See README.md)
- Added new user_agent option
### Breaking Changes!
- As previously noted, "includeAllDay" was deprecated with v2.9.0.  This version removes support for it. Please use "include_all_day" instead!
- Python 3.10 is now required!
- HA 2022.7 is now required!

## 3.0.3 2022/07/19
- Fixed #57
- Updated ics dependency to 0.7.2
- Updated icalendar dependency to 4.1.0

## 3.0.2 2022/06/30
- Updated dependencies

## 3.0.1 2022/06/28
- Fixed #54 which I believe was introduced by PR 71887 of home-assisstant/core. This fix reduces some of the aggressive caching, since the HA calendar code now behaves differently. Given the changes, caching the result of async_get_events is undesirable.
- This may also fix #56
- Applied fix from PR 72922 for home-assistant/core to reduce memory copies

## 3.0.0 2022/05/09
- Refactored to use new CalendarEvent and CalendarEntity classes from HA

## 2.9.0 2022/04/19
- Significant refactoring to change how data is cached and when; should resolve #38
- Added new option, download_interval to set the time between downloading the calendar.  Set to a multiple of 15.
- Renamed includeAllDay to be include_all_day to better match other options.
  The old name will continue to work until version 3.1.0.
- This release includes some aggressive data caching, and will consume more memory. However, CPU usage should be signficantly reduced, especially if download_interval is set to a value of 60 or more. A future release will attempt to reduce the memory usage.

## 2.8.2 2022/04/04
- Breaking change! Requires Home Assistant 2022.4 or later
- Fixed bug with error messages
- Fixed #48

## 2.8.1 2022/03/31
- Breaking change! Requires Home Assistant 2022.4 or later
- Fixed code to work with upcoming 2022.4 releases
- Refactored internal code for better test coverage

## 2.8.0 2022/03/31
WITHDRAWN -- See 2.8.1 instead.

## 2.7.0 2022/03/29
- Removed icalevents parser
- Corrected manifest.json and hacs.json

## 2.6.1 2022/03/04
- Added additional output to some error conditions

## 2.6.0 2022/03/01
- Fixed some problems with rie parser
- Added new "days" option so the next event will be shown better (see issues #43 & #44, and PR #33)
- Added more unit tests

## 2.5.0 2022/01/03
- Added new parser, "rie" and made it the default.

## 2.1.2 2022/01/03
- Fixed ics parser

## 2.1.1 2022/01/03
- Fixed deprecated device_state_attributes
- Updated internal code to remove duplicated methods
- Updated unit tests and infrastructure
- Updated minimum HA version to 2021.4.0

## 2.1.0 2021/10/19
- Added code to cache calls to async_get_events, which might reduce CPU usage
- Added code to cache calls to download the calendar data
- Note: the above items are not configurable yet
- Fixed resource leak

## 2.0.0 2021/08/11
- This is a breaking change, even for users of the 2.0 beta releases.  Uninstall and re-install this platform, do not update!
- Calendar platform name has changed; use "ics_calendar" instead of "ics" now
- You can now switch which parser is used on a per-calendar basis; see the parser option in README.md

## 2.0.0-beta12 2021/08/11 (NOT FOR GENERAL USE)
- Internal fixes

## 2.0.0-beta11 2021/08/11 (NOT FOR GENERAL USE)
- Changed platform name to "ics_calendar" to match directory name

## 2.0.0-beta10 2021/08/10 (NOT FOR GENERAL USE)
- Updated code to allow switching parsers based on which calendar, and eliminating the "use the beta" or "use the non-beta" replies
- Added some unit tests
- Fixed #34
- Fixed #35

## 2.0.0-beta9 2021/06/18
- Fixed #30, thanks to dannytrigo.  I believe this one affected only the beta

## 2.0.0-beta8 2021/04/12
- Added version key to manifest.json which is now required by Home Assitant

## 1.0.7 2021/04/12
- Added version key to manifest.json which is now required by Home Assitant

## 2.0.0-beta7 2020/10/20
- Fixed #20

## 1.0.6 2020/10/20
- Improved error handling, based on fixing #20 for the beta version
- Updated imports for arrow (see issue #16)

## 2.0.0-beta6 2020/09/11
- Added support for HTTP Basic Auth and Digest Auth (see issue #13)

## 1.0.5 2020/09/11
- Added support for HTTP Basic Auth and Digest Auth (see issue #13)

## 2.0.0-beta5 2020/09/09
- Fixed issue #15
- Merged PR #14
- Fixed issue #11

## 1.0.4 2020/09/09
- Fixed issue #15
- Merged PR #14
- Documented includeAllDay

## 1.0.3.1 2020/06/05
- Fixed #11
- Fixed I/O to be async properly
- Updated all dates to be local timezone if there's no timezone instead of UTC.

## 1.0.2 2020/02/04
Fixed issue #7

## 1.0.1 2020/01/16
Added work-around for issue #5

## 1.0.0 2019/08/15
Initial release
