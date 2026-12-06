# Contributing to kvick-rules

This repository holds Kvick's default commands. The full guide, for all three Kvick repositories, is on the site:
**[kvick.56k.guru/contributing](https://kvick.56k.guru/contributing/)**; the part for rule packs is
[kvick.56k.guru/contributing/rules](https://kvick.56k.guru/contributing/rules/).

| You want to | Go to |
|---|---|
| Suggest a command that opens a link, without git | A [*Suggest a command*](https://github.com/Hexagon/kvick-rules/issues/new?template=command.yml) issue |
| Add or fix a default command, or a pack | This repository: a pull request against `main` |
| A command only you need | Your own `rules.toml` in the app: no pull request needed |
| A new field or placeholder in the rule syntax | [kvick](https://github.com/Hexagon/kvick) first, where the engine is |
| Report a bug in the app, or suggest a feature | [kvick issues](https://github.com/Hexagon/kvick/issues) |

## Suggest a command (an issue)

Fill in the [*Suggest a command*](https://github.com/Hexagon/kvick-rules/issues/new?template=command.yml) form. A bot
checks it, runs the examples against the engine and replies with the rule as TOML; edit the issue until it passes.
If the maintainer adds the `accepted` label, the bot opens the pull request. See
[kvick.56k.guru/contributing/rules](https://kvick.56k.guru/contributing/rules/#suggest-a-command-without-git).

## How (a pull request)

1. Add your rules to the pack they belong in, or a new `packs/<name>.toml` with a `[pack]` table.
2. Every rule has a `description` and at least one example. Examples are tests: CI checks that each one opens
   exactly what it says.
3. A new trigger is registered in `triggers.toml` in the same pull request.
4. Run the checks and open the pull request. One pack or change per pull request.

```sh
python3 scripts/check.py --base main                               # here
KVICK_RULES_DIR=$PWD/../kvick-rules/packs ./gradlew :core:jvmTest  # in a kvick checkout next to this one
```

## Triggers are permanent

`triggers.toml` is **append only**. A trigger is never removed, moved to another pack or given another meaning; it
can only be retired (`retired = true`) and then stays reserved. Changes to it need the maintainer's review
(CODEOWNERS). Pick a trigger that is short and that many people would expect.

## What a pack may contain

- Public, stable URLs, without tracking parameters.
- No `[alias]` (aliases belong to the user); `[defaults]` only for general values, never personal ones.
- `[[setting]]` keys are unique across packs and never change meaning.
- Only fields the engine knows ([syntax](https://kvick.56k.guru/rules/)).

## License

Contributions are licensed under [MIT](LICENSE), like the rest of this repository. The name "Kvick" and its logo
are not covered by the license. See [Licenses](https://kvick.56k.guru/contributing/licenses/).
