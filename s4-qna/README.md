# S4 Q&A

S4 Q&A helps you clarify an interactive task one numbered question at a time. It summarizes the agreed scope and asks for confirmation before starting. In use, questions, options, and confirmations follow the language of your request and conversation. You can specify separate languages for the conversation and the deliverable.

## Install

Install `s4-qna` directly from its GitHub folder using the Skills CLI. You need Node.js 22.20.0 or later with npm, Git, and the agent you want to use. Run the command for your agent in Windows PowerShell, macOS Terminal, or a Linux shell.

### Codex

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-qna --skill s4-qna --agent codex --global --copy --yes
```

### Claude Code

```sh
npx --yes skills add https://github.com/S4MUEL-404/SKILLS/tree/main/s4-qna --skill s4-qna --agent claude-code --global --copy --yes
```

### Install from an extracted ZIP

From the directory containing the extracted `s4-qna` folder, run this command for Codex. For Claude Code, use `--agent claude-code`.

```sh
npx --yes skills add ./s4-qna --skill s4-qna --agent codex --global --copy --yes
```

## Use

Open a new session after installing the skill.

- **Codex** — Select `s4-qna` from the `$` skill picker or enter `$s4-qna Help me clarify the requirements for a product launch announcement.` Codex uses `agents/openai.yaml` to disable automatic invocation. [Codex skills documentation](https://developers.openai.com/codex/skills)
- **Claude Code** — Enter `/s4-qna Help me clarify the requirements for a product launch announcement.` Claude Code reads the instructions from `SKILL.md` and uses its own invocation settings. If you need Claude Code to enforce manual invocation, add `disable-model-invocation: true` to the front matter of the Claude Code copy. [Claude Code skills documentation](https://code.claude.com/docs/en/skills)

Answer each question by number. If the question allows multiple selections, separate the numbers with commas. Review the final summary and choose the start option when you are ready.

## Update

Rerun the install command for your agent to update `s4-qna`, then open a new session. Reapply any agent-specific settings you added to the installed copy.

## Troubleshoot GitHub installation

If the installer reports a clone or authentication error, check whether Git can read the installation branch.

```sh
git ls-remote --exit-code https://github.com/S4MUEL-404/SKILLS.git refs/heads/main
```

Exit code `2` means Git could reach the repository but found no `main` branch. If Git reports an authentication error, verify that your GitHub account can read the repository and that Git is configured to use that account.
