# Instruktioner för kodagenter

Det här repot innehåller regelpaket för Kvick. Relaterade repon:

| Repo | Roll | Lokal sökväg (om utcheckat) |
|---|---|---|
| [Hexagon/kvick](https://github.com/Hexagon/kvick) | App och regelmotor (`core/`). **Äger syntaxen.** | `../kvick` |
| **Hexagon/kvick-rules** | Regelpaket (detta) | `../kvick-rules` |
| [Hexagon/kvick-site](https://github.com/Hexagon/kvick-site) | kvick.56k.guru. Listar paketen på `src/rules/index.md`. Galleriet genereras senare från `packs/`. | `../kvick-site` |

- Syntaxen definieras i kvick (`docs/plan/04-rules.md`, och senare av
  parserns tester i `core/`). Hitta inte på nya fält här. Behövs ett nytt
  fält, ändra det i kvick först.
- Varje regel ska ha `description` och `examples` (inmatning → förväntat mål).
  Exemplen är tänkta att köras som tester mot `core` när den finns.
- Använd bara publika, stabila URL:er. Inga spårningsparametrar.
- Lägger du till, byter namn på eller tar bort ett paket, uppdatera README här och paketlistan i
  `kvick-site/src/rules/index.md`.
