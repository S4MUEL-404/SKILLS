# S4 Ilustration Geometric

Redraw a supplied photo as a square retro geometric illustration using the included visual references. The result uses angular color shapes, expressive eyes, dry-pencil lines, open cream paper, and the fixed `@S4MUEL` signature. Conversation language follows your request. Any title you supply is reproduced as written.

## Install

These commands install only `s4-illustration-geometric`. Run them in PowerShell or a macOS or Linux shell with Node.js 22.20.0 or later, npm, and Git.

### Codex

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-illustration-geometric --skill s4-illustration-geometric --agent codex --global --copy --yes
```

### Claude Code

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-illustration-geometric --skill s4-illustration-geometric --agent claude-code --global --copy --yes
```

### Install from an extracted ZIP

Run this command from the directory containing the extracted `s4-illustration-geometric` folder. Use `--agent claude-code` for Claude Code.

```sh
npx --yes skills add ./s4-illustration-geometric --skill s4-illustration-geometric --agent codex --global --copy --yes
```

## Use

Open a new session and attach or point to the photo you want to redraw.

- **Codex** — Select **S4 Ilustration Geometric** from the skill picker, or enter `$s4-illustration-geometric Redraw this photo as a retro geometric illustration.` [Codex skills documentation](https://developers.openai.com/codex/skills)
- **Claude Code** — Enter `/s4-illustration-geometric Redraw this photo as a retro geometric illustration.` [Claude Code skills documentation](https://code.claude.com/docs/en/skills)

The session needs an image generation tool that accepts the source photo and both included reference images in one call. If you want a title in the artwork, supply its exact text with the photo.

## Update

Rerun the installation command for your agent, then open a new session. Local installation updates that agent's installed files. An account-level Cloud skill uses its separately imported package.
