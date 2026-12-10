# Claude skills in this repo

Claude Code picks these up automatically when you open this folder.

| Skill | Where it comes from | What it does |
| --- | --- | --- |
| `instagram-poster` | Written for this project | Makes Damini's photos and videos on RunPod and publishes them to Instagram. |
| `ig-*` (13 skills) | [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) by Jake Schincariol, MIT license (see `LICENSE-instagram-agent-skill`), copied at commit `d03c56b` | Writes the content: Reel hooks and scripts (`/ig-reel`), captions (`/ig-caption`), carousels, stories, a weekly plan (`/ig-plan`), comments, replies, DMs, profile score, audits, and a humanizer (`/ig-human`). It never posts anything. |

They work together: the `ig-*` skills write the words, `instagram-poster` makes the
media and posts it after you say yes.

The `ig-*` skills read Damini's voice from `~/.claude/instagram/voice.md` on your
computer. Fill in `config/voice.md` in this repo, then copy it there:

```bash
mkdir -p ~/.claude/instagram && cp config/voice.md ~/.claude/instagram/voice.md
```

To update the `ig-*` skills later, copy the `skills/ig-*` folders from the upstream
repo over the ones here.
