# kvick-rules

The default rules of [Kvick](https://github.com/Hexagon/kvick): the packs the app ships with, and the registry of
**default triggers**, the first word of a command (`gh`, `npm`, `t` …).

| File | |
|---|---|
| [triggers.toml](triggers.toml) | The registry. **Append only**: a trigger, once registered, keeps its pack and meaning for good. |
| [packs/github.toml](packs/github.toml) | `gh <repo>`, `gh <repo> #42`, `pr`, `issues`, `actions`; your own pages: `gh feed`, `notifications`, `settings`, `pulls`, `issues`, `stars`, `new` |
| [packs/ai.toml](packs/ai.toml) | `c` (Claude), `cc` (Claude Code): a new chat or session with your text filled in |
| [packs/dev-docs.toml](packs/dev-docs.toml) | `npm`, `jsr`, `crate`, `mdn` |
| [packs/everyday.toml](packs/everyday.toml) | `t` (timer), `a` (alarm), `map`, `wp` and `w` (Wikipedia), `yt` |
| [packs/media.toml](packs/media.toml) | `sp` (Spotify), `imdb` |
| [packs/phone.toml](packs/phone.toml) | `s` (settings): `s hotspot`, `s bt`, `s juicessh` (app info) |
| [packs/social.toml](packs/social.toml) | `ig` (Instagram), `x`, `r` (Reddit): profiles and subreddits, in the app when installed |

The syntax is defined by the engine in Hexagon/kvick (see
[04-rules.md](https://github.com/Hexagon/kvick/blob/main/docs/plan/04-rules.md)).

A trigger alone (`npm`, `x`, `yt` …) opens the site itself.

## Settings

A pack declares what the user can set, and the app shows it under the pack (like extension preferences in Raycast
or workflow configuration in Alfred):

```toml
[[setting]]
key = "github_owner"            # used in open as {github_owner}; unique across packs, never renamed
title = "Your GitHub user or organization"
description = "gh croner opens <this>/croner."
type = "text"                   # text | list (comma separated) | choice (with options = [...])
default = ""                    # used until the user sets a value
placeholder = "hexagon"
required = true                 # until set, the pack's triggers offer a row that opens this setting
```

Users can also turn a pack off on their phone; its triggers stay reserved.

## Default triggers and your own

- The triggers in `triggers.toml` mean the same thing in every copy of Kvick and in every version. They are never
  removed, moved to another pack or given another meaning; one can only be retired (`retired = true`), and it then
  stays reserved.
- On a device, the user's own `rules.toml` can define any trigger, including one of these: a trigger defined there
  replaces the default rules for that trigger on that device only.

## Checks

```sh
python3 scripts/check.py               # packs and triggers.toml agree
python3 scripts/check.py --base main   # and the registry is append only
```

CI also runs every example of every pack against the engine in Hexagon/kvick, with `github_owner = "hexagon"` set
as a user would. Changes to `triggers.toml` need the maintainer's review (CODEOWNERS).

## Contributing

Suggest a command with the [*Suggest a command*](https://github.com/Hexagon/kvick-rules/issues/new?template=command.yml)
issue form: a bot checks it and, once the maintainer accepts it, opens the pull request
(`.github/workflows/command-request.yml`, `scripts/issue_rule.py`). Or open a pull request yourself:
See [CONTRIBUTING.md](CONTRIBUTING.md) and [kvick.56k.guru/contributing](https://kvick.56k.guru/contributing/rules/).
One pull request per pack or change; a new trigger is registered in `triggers.toml` in the same pull request.

## License

[MIT](LICENSE). The name "Kvick" and its logo are not covered by the license.
