<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Expulsion (Andrew Harris): Game Mods and Tools" src="assets/header-light.svg" width="100%">
</picture>

<div align="center">

I'm a C# and .NET developer, with Lua and Python alongside, building tools for games: a Path of Exile 2 overlay, World of Warcraft 3.3.5a addons for [AzerothCore](https://github.com/azerothcore/azerothcore-wotlk) servers, a .NET desktop launcher, and C# mods for [Erenshor](https://store.steampowered.com/app/2382520/Erenshor/). I build them end to end, from data pipelines and UI libraries to tests, release CI and documentation.

**[Portfolio and Resume →](https://iexpulsion.github.io/)**

![C#](https://img.shields.io/badge/C%23-512BD4?style=flat-square&logo=dotnet&logoColor=white) ![Lua](https://img.shields.io/badge/Lua-2C2D72?style=flat-square&logo=lua&logoColor=white) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Dart](https://img.shields.io/badge/Dart-0175C2?style=flat-square&logo=dart&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white) ![.NET](https://img.shields.io/badge/.NET-512BD4?style=flat-square&logo=dotnet&logoColor=white) ![Avalonia](https://img.shields.io/badge/Avalonia-8B44AC?style=flat-square&logo=avaloniaui&logoColor=white) ![Unity](https://img.shields.io/badge/Unity-000000?style=flat-square&logo=unity&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
  <img alt="Release downloads across my projects, updated daily" src="assets/stats-light.svg" width="100%">
</picture>

## Path of Exile 2

<a href="https://iexpulsion.github.io/ExileLens/"><img alt="ExileLens: hover an item, press F2, know what to do with it" src="assets/promos/exilelens.svg" width="100%"></a>

A Path of Exile 2 overlay, in beta: hover an item, press F2, and it says whether to equip, craft, salvage or sell it for your build.

[Website](https://iexpulsion.github.io/ExileLens/) · [Downloads](https://github.com/iExpulsion/ExileLens-Releases/releases) · [Issues](https://github.com/iExpulsion/ExileLens-Releases/issues)

- .NET 10 and Avalonia, rewritten from an earlier Python version; golden tests hold the Python version's answers for every test item, mod line and popup, and the .NET version has to match them.
- Reads only the item text the game copies on Ctrl+C and the screen, using Windows' built-in text recognition for the Character panel. It never reads game memory or sends input on its own.
- Build Lab runs Path of Building's own calculations headless on its LuaJIT runtime, downloaded and verified from its update manifest, to rank skills and generate loot filters, gear weights and passive tree routes.

## World of Warcraft 3.3.5a Addons

<a href="https://github.com/iExpulsion/QuestGPS"><img alt="QuestGPS: your quest log, turned into a route" src="assets/promos/questgps.svg" width="100%"></a>

A quest helper, in alpha: map markers, a quest tracker and a route through every pickup, objective and turn-in in your zone, with an arrow to the next stop.

- Built from AzerothCore's world database and the client's data, and decides which quests your character can take by the server's own rules: prerequisites, exclusive groups, breadcrumbs, reputation and quest conditions.
- Routes travel between zones through the passes worked out from the server's navigation mesh, and take flight paths, boats and portals when they're quicker.
- Every data build measures its coverage by running the addon's own objective code against the built data: 99.4% of the 8,245 quests a character can do have their giver, every objective and turn-in placed.
- Server-specific quests and travel come from a module, [QuestGPS-Synastria](https://github.com/iExpulsion/QuestGPS-Synastria).

<a href="https://github.com/iExpulsion/InstanceGPS"><img alt="InstanceGPS: every boss, the shortest way there" src="assets/promos/instancegps.svg" width="100%"></a>

A dungeon and raid GPS: an arrow, a map route and a boss tracker for every Classic, TBC and Wrath instance.

- A Python build pipeline turns the client's DBC files and AzerothCore's world database into the addon's data.
- Walking routes come from the server's own navigation mesh, with teleporter unlocks, heroic-only bosses and faction differences modeled from its scripts ([how the routes are made](https://github.com/iExpulsion/InstanceGPS/blob/main/docs/ROUTES.md)).
- A documented module API lets a server's differences live in a separate addon, like [InstanceGPS-Synastria](https://github.com/iExpulsion/InstanceGPS-Synastria).

<a href="https://github.com/iExpulsion/RotationAssist"><img alt="Rotation Assist: your whole priority list, on one key" src="assets/promos/rotationassist.svg" width="100%"></a>

One-button rotations: priority lists with triggers, modes and an on-screen Rotation Button.

- Works inside the game's secure action rules, which block addons from choosing spells in combat directly.
- Tested outside the game with a Lua harness that mocks the client API; CI syntax-checks and packages each release.
- Server-specific classes and spells come from a module, [RotationAssist-Synastria](https://github.com/iExpulsion/RotationAssist-Synastria).

<a href="https://github.com/iExpulsion/MaterialCraftUI"><img alt="MaterialCraftUI: Material 3 windows for your addon" src="assets/promos/materialcraftui.svg" width="100%"></a>

The UI library behind all of my addons: a flat style kit on Material 3 color roles, in one file.

- Themes, swappable skins, tables, lists, pickers and window scaling, shared by vendoring a stamped copy into each addon so every addon ships the exact version it was tested with.
- Its own test suite and tagged releases with a changelog.

## Synastria

<a href="https://github.com/iExpulsion/SynastriaLauncher"><img alt="Synastria Launcher: patches, addons and mods in one window" src="assets/promos/launcher.svg" width="100%"></a>

A desktop launcher that patches the game client, keeps addons up to date and installs optional mods from one window.

- .NET 10 and Avalonia 12, shipped as one self-contained, trimmed exe, with the logic in a UI-free core library.
- Client patches load at startup through a small native DLL that CI compiles alongside the app, so every change can be switched off and undone.
- xUnit tests, including parity tests that run the older PowerShell patcher it replaced and compare the results.

<a href="https://github.com/iExpulsion/SynastriaCompanion"><img alt="Synastria Companion: cleaner replacements for Synastria's own windows" src="assets/promos/companion.svg" width="100%"></a>

Replaces the server's own windows with one consistent window: perks, transmog, attunes, loot and the resource bank.

- Hooks the game's window functions, so the server's own buttons and spells open Companion instead, with a way back to the original.
- Shares attune progress with friends over a paced message queue that stays well under the server's chat rate limit.
- Works alone or beside Build Suite through a small, documented API, never the other's internals.

<a href="https://github.com/iExpulsion/SynastriaBuildSuite"><img alt="Synastria Build Suite: save, share and apply a whole build in one place" src="assets/promos/buildsuite.svg" width="100%"></a>

Saves, shares and applies whole character builds: perks, talents, glyphs, gear, affix priority and notes.

- Imports the community's existing build formats and exports its own versioned share strings.
- Applies a build only after showing every change it will make, with a talent calculator built from the game's own data.
- Works alone or beside Companion through the same documented API.

## Erenshor Mods

Earlier BepInEx plugins for [Erenshor](https://store.steampowered.com/app/2382520/Erenshor/), written in C# with Harmony patches. These are kept for source reference; my newer mods are on [Erenshor Vault](https://erenshorvault.app/).

| Mod | What It Does |
| --- | --- |
| [WikiMap](https://github.com/iExpulsion/Expulsion.Erenshor.WikiMap) | Replaces the in-game map with the Erenshor Wiki's, showing zone levels and routes. |
| [ZoneInfo](https://github.com/iExpulsion/Expulsion.Erenshor.ZoneInfo) | Shows a zone's level range alongside its name when you enter it. |
| [VendorInfo](https://github.com/iExpulsion/Expulsion.Erenshor.VendorInfo) | Shows sell and purchase prices when you hover over an item. |
| [Wellstone](https://github.com/iExpulsion/Expulsion.Erenshor.Wellstone) | Adds a spell that teleports you to your last Wishing Well. |
| [SpellSkillCleanupFix](https://github.com/iExpulsion/Expulsion.Erenshor.SpellSkillCleanupFix) | Removes invalid spell and skill IDs from a save before it loads, so removing a spell mod can't break a character. |
