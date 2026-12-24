# Instruktioner för kodagenter

Det här repot innehåller standardreglerna för Kvick och registret över standardtriggers. Relaterade repon:

| Repo | Roll | Lokal sökväg (om utcheckat) |
|---|---|---|
| [Hexagon/kvick](https://github.com/Hexagon/kvick) | App och regelmotor (`core/`). **Äger syntaxen.** Kopierar `packs/` och `triggers.toml` med `scripts/sync-rules.sh`. | `../kvick` |
| **Hexagon/kvick-rules** | Regelpaket och triggerregister (detta) | `../kvick-rules` |
| [Hexagon/kvick-site](https://github.com/Hexagon/kvick-site) | kvick.56k.guru. Listar paketen på `src/rules/index.md`. | `../kvick-site` |

## triggers.toml är strikt skyddad

- **Ändra eller ta aldrig bort en befintlig trigger** i `triggers.toml`. Byt inte heller dess `pack`, `meaning`
  eller `since`. Det enda tillåtna är att lägga till nya triggers och att sätta `retired = true`.
- Lägg inte till en ny trigger utan att användaren uttryckligen har bett om just den triggern. En trigger är
  permanent.
- `python3 scripts/check.py --base main` måste passera innan du säger att du är klar.

## Paket

- Syntaxen definieras i kvick (`docs/plan/04-rules.md` och motorns tester i `core/`). Hitta inte på nya fält här.
  Behövs ett nytt fält, ändra det i kvick först.
- Varje regel ska ha `description` och `examples`. Exemplen körs mot motorn med `github_owner = "hexagon"`.
  Kör dem lokalt med `KVICK_RULES_DIR=$PWD/packs ./gradlew :core:jvmTest` i kvick.
- Det användaren kan ställa in för ett paket deklareras som `[[setting]]` (nyckel, titel, beskrivning, typ `text`,
  `list` eller `choice`, standardvärde). Appen visar dem under paketet i inställningarna. Nycklarna är unika över
  alla paket och ändrar aldrig betydelse, eftersom användarnas värden sparas under dem.
- Paket har inga `[alias]`, eftersom alias tillhör användaren. `[defaults]` får bara ha generella värden, som
  `wikipedia_lang = "en"`, och aldrig personliga.
- Använd bara publika, stabila URL:er. Inga spårningsparametrar.
- **Regelförslag via issues:** formuläret `.github/ISSUE_TEMPLATE/command.yml` läses av `scripts/issue_rule.py`
  (`draft`, `apply`, `marker`, `failures`) i `.github/workflows/command-request.yml`. Ändras syntaxen eller paketfälten,
  ändra formuläret och skriptet i samma pass. Formulärets paketlista ska ha alla paket (`check.py` kontrollerar).
  Issue-texten är opålitlig: den får bara nå skriptet via en miljövariabel.
- Lägger du till, byter namn på eller tar bort ett paket, uppdatera README här och paketlistan i
  `kvick-site/src/rules/index.md`. Kör sedan `scripts/sync-rules.sh` i kvick.
