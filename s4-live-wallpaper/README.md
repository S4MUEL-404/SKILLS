# S4 Live Wallpaper

Turn a still image or short clip into an iPhone Lock Screen Live Photo. The packager creates an HEIC cover, a matching MOV, and the complete `.pvt` import bundle inside a ZIP. Requests, updates, and delivery notes follow the user's conversation language.

## Install

Use Node.js 22.20.0 or later, npm, and Git. Each command installs only `s4-live-wallpaper`.

### Codex

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-live-wallpaper --skill s4-live-wallpaper --agent codex --global --copy --yes
```

### Claude Code

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-live-wallpaper --skill s4-live-wallpaper --agent claude-code --global --copy --yes
```

### Install from an extracted ZIP

Run this from the directory containing the extracted `s4-live-wallpaper` folder. For Claude Code, use `--agent claude-code`.

```sh
npx --yes skills add ./s4-live-wallpaper --skill s4-live-wallpaper --agent codex --global --copy --yes
```

## Use

Open a new session. Attach the source image or clip, or describe the artwork you want. Specify the phone and display when relevant.

- **Codex** — Select **S4 Live Wallpaper** or enter `$s4-live-wallpaper Turn this clip into an iPhone Duo outer-display Live Photo.` [Codex skills documentation](https://developers.openai.com/codex/skills)
- **Claude Code** — Enter `/s4-live-wallpaper Turn this clip into an iPhone Duo outer-display Live Photo.` [Claude Code skills documentation](https://code.claude.com/docs/en/skills)

Image generation or semantic image editing requires a compatible image tool. The packager accepts a prepared motion clip and runs on Linux, including a compatible Codex Cloud environment. See the [Lock Screen specification](references/lock-screen.md) for dependencies, cropping, overlay inputs, and timing.

### Run the packager directly

From the installed skill directory in Linux, run the following with an already-cropped outer-display clip.

```sh
python3 scripts/make_wallpaper.py input.mov Wallpaper_PVT.zip
```

Extract the output ZIP on a Mac and drag the whole `.pvt` bundle into Photos. Sync the resulting Live Photo to the iPhone. On the iPhone, open it in Photos, choose **Share → Use as Wallpaper**, and enable Live Photo motion. Verify it by locking and waking the target display.

## Update

Rerun the install command for your agent, then open a new session.
