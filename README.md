# omnipy-menu
Single-file universal overlay mod, live AST walkthrough, and UI toolkit for Ren'Py 7 &amp; 8 (PC &amp; Android/JoiPlay).
# OmniPy Menu v1.0 (`omnipy_menu.rpy`)

**Universal Ren'Py Mod, Live Walkthrough & UI Toolkit for Ren'Py 7 & 8 (PC & Android/JoiPlay)**

OmniPy Menu is a single-file Ren'Py overlay mod designed for live stat and save editing, automatic 4-tier color-coded AST walkthroughs, script searching, media/audio tools, per-game upscaling, and modern frosted-glass theming.

## Screenshots

### Live 4-Tier Color-Coded Walkthrough & Meter HUD
![Walkthrough Overlay](walkthrough.png)

### Stats & Saves Manager (iPhone Glass Theme)
![Stats and Saves Menu](stats.png)

### Themes, Per-Game Upscaling & UI Controls
![Tools and Theme Settings](tools.png)

## Features

* **Live Auto-Updating Walkthrough & 4-Tier Color Coding:**
  * Recalculates choice rankings automatically whenever game stats or menus change—no second click needed.
  * Color-coded tags: **Green (`BEST`)** for top safe positive picks, **Gold (`LOCKED+`)** for higher-scoring locked options, **Orange (`CAUTION`)** for stat or score drops, **Red (`LOCKED` / `BAD END`)** for locked choices or bad endings, and **Neutral (`OPEN`)** for standard picks.
  * Includes **Spoiler-Free** hints, one-tap **Unlock**, upcoming `if`-check inspection, choice history with **Choice Stats**, and **Bookmarks**.
* **Stats & Saves Manager:**
  * Nested **Deep** search (objects, dicts, lists), **All+** toggle, type filters (**Numbers**, **Switches**, **Text**, **Groups**), and **Current Run** / **All Saves** views.
  * Edit values live, create new stats/switches, **Boost All**, **Lock (`Freeze`)**, **Pin** to a live HUD, and compare changes with **Snapshot + Diff**.
* **Scenes, Script Search & Media:**
  * Scene label jump/replay and in-memory script search across **Lines**, **Choices**, **Checks**, **Jumps**, and **Code**.
  * Image, video, and audio browsers with looping/mixer controls, character renaming, save slot manager, **Auto-Save Choice** backups, and JSON preset import/export.
* **Per-Game Upscaling & Draggable Progress Bar HUD:**
  * Per-game scaling modes (**Off**, **Crisp** `1.5x`/`2x`, **Smooth** `1.5x`/`2x`) paired with an **`Auto Upscale`** toggle and Media Viewer scaling.
  * Draggable live **Progress Bar HUD** for pinned numeric stats (`100` to `9999` scale caps).
* **iPhone Glass, Material You & Readable Text:**
  * **iPhone Glass** theme (4 frosted tints) and **Material You Expressive** themes (Wallpaper sync + custom hex seeds) with larger, legible UI text.

## How to Install

1. Download **`omnipy_menu_v1.0.zip`** from the **Releases** page (or download `omnipy_menu.rpy` directly).
2. Extract **`omnipy_menu.rpy`** into your target game's **`game/`** folder.
3. Delete any older mod `.rpy` or `.rpyc` files in `game/` if updating.
4. Launch the game and tap **`MOD`** to open **OmniPy Menu**.

> **Note:** Editing variables, unlocking choices, or enabling layer transforms can behave differently across games and JoiPlay builds. Save beforehand and toggle `Auto Upscale` off if a game's UI or sprites look off.
