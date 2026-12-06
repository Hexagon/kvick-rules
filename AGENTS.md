# Instruktioner för kodagenter

Det här repot innehåller regelpaket för Kvick. Relaterade repon:

| Repo | Roll | Lokal sökväg (om utcheckat) |
|---|---|---|
| [Hexagon/kvick](https://github.com/Hexagon/kvick) | App och regelmotor (`core/`). **Äger syntaxen.** | `../kvick` |
| **Hexagon/kvick-rules** | Regelpaket (detta) | `../kvick-rules` |
| [Hexagon/kvick-site](https://github.com/Hexagon/kvick-site) | Webbplats. Läser `packs/` för regelgalleriet. | `../kvick-site` |

- Syntaxen definieras i kvick (`docs/plan/04-rules.md`, och senare av
  parserns tester i `core/`). Hitta inte på nya fält här. Behövs ett nytt
  fält, ändra det i kvick först.
- Varje regel ska ha `description` och `examples` (inmatning → förväntat mål).
  Exemplen är tänkta att köras som tester mot `core` när den finns.
- Använd bara publika, stabila URL:er. Inga spårningsparametrar.
- Byter du namn på ett paket eller en fil, uppdatera länkarna i README och
  meddela kvick-site, eftersom galleriet länkar dit.
