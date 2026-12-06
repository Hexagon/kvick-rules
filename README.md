# kvick-rules

Delade regelpaket för [Kvick](https://github.com/Hexagon/kvick). Varje fil i
`packs/` är en TOML-fil som kan importeras i appen.

**Status:** utkast. Syntaxen är inte låst än, och den gäller enligt
[kvick/docs/plan/04-rules.md](https://github.com/Hexagon/kvick/blob/main/docs/plan/04-rules.md).

| Paket | Innehåll |
|---|---|
| [packs/github.toml](packs/github.toml) | `gh <repo>`, issues, PR, actions |
| [packs/dev-docs.toml](packs/dev-docs.toml) | npm, jsr, MDN, crates |
| [packs/everyday.toml](packs/everyday.toml) | Timer, karta, Wikipedia |

Paketen visas i galleriet på webbplatsen ([kvick-site](https://github.com/Hexagon/kvick-site)).

## Bidra

En pull request per paket eller ändring. Varje regel ska ha `description`
och minst ett exempel i `examples`.

## Licens

CC0-1.0 (förslag). Regler ska kunna kopieras fritt.
