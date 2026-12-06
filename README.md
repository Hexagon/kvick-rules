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
| [packs/social.toml](packs/social.toml) | `ig` (Instagram), `x`: profiles, in the app when installed |

The syntax is defined by the engine in Hexagon/kvick (see
[04-rules.md](https://github.com/Hexagon/kvick/blob/main/docs/plan/04-rules.md)).

A trigger alone (`npm`, `x`, `yt` …) opens the site itself.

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

One pull request per pack or change. A new trigger is registered in `triggers.toml` in the same pull request as the
rules that use it. Every rule has a `description` and at least one example.

## License

[MIT](LICENSE). The name "Kvick" and its logo are not covered by the license.
