<p align="center">
  <img src="images/featured.png" alt="Better Discord Rich Presence">
</p>

# Better Discord Rich Presence

Show what you're working on in Blender directly in your Discord profile.

![Blender](https://img.shields.io/badge/Blender-4.5%2B-orange)
![License](https://img.shields.io/badge/License-GPL--3.0-blue)
![Version](https://img.shields.io/badge/Version-1.1.0-green)

## Features

- **Live status:** file name, mode, active object, object and face count
- **Render status:** engine and samples; for animations also frame, progress in % and time left
- **Blender version** shown as the activity name
- **Presets:** Full, Minimal, Private, Streaming
- **Activity type:** Playing, Watching or Listening
- **Custom text** with placeholders: `{file}` `{mode}` `{object}` `{objects}` `{faces}` `{engine}` `{version}`
- **Profile buttons:** up to two links (e.g. Portfolio, ArtStation)
- **Privacy:** hide the real file name, mark files as private, or pause the presence for whole folders
- **Live preview** of what Discord shows, right in the sidebar
- **English and German** interface

## Screenshots

| Sidebar | Preferences |
| --- | --- |
| ![Sidebar](images/sidebar.png) | ![Preferences](images/preferences.png) |

## Installation

1. Download the latest `better_discord_rich_presence-x.x.x.zip` from [Releases](https://github.com/unkn0wn-1337/better-blender-discord-rpc/releases)
2. Drag the ZIP into Blender, or go to **Edit > Preferences > Get Extensions > ⌄ > Install from Disk**
3. Enable **Better Discord Rich Presence**

## Setup

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications). Its name is shown when the Blender version is turned off
2. Paste its **Application ID** in the add-on preferences
3. Under **Rich Presence > Art Assets**, upload a logo named `blender`
4. Start the Discord desktop app and enable activity sharing in Discord's settings
5. Open the 3D Viewport sidebar (**N**) > **unkn0wn** tab to choose what is shown

## Requirements

- Blender 4.5 or newer (tested with 4.5 LTS and 5.3)
- Discord desktop app (the browser version does not support Rich Presence)
- No internet connection or third-party libraries needed; the add-on talks to Discord locally

## Placeholders

| Placeholder | Example |
| --- | --- |
| `{file}` | `character_final.blend` |
| `{mode}` | `Sculpt Mode` |
| `{object}` | `Head` |
| `{objects}` | `12` |
| `{faces}` | `48,320` |
| `{engine}` | `Cycles` |
| `{version}` | `4.5.17 LTS` |

Empty placeholders are removed together with their separator.

## Support

Found a bug or have an idea? [Open an issue](https://github.com/unkn0wn-1337/better-blender-discord-rpc/issues).

## License

[GPL-3.0-or-later](LICENSE) © 2026 [unkn0wn1337](https://unkn0wn1337.de/)
