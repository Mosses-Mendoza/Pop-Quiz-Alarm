# Professional Subjects

Downloadable question packs for Pop Quiz Alarm. The app reads them from this folder on the `main` branch:

```
https://raw.githubusercontent.com/Mosses-Mendoza/Pop-Quiz-Alarm/main/ProfessionalSubjects/catalog.json
```

People choose which subjects to download in **Settings › Professional Subjects**. Downloaded subjects are saved on the device, so alarms keep working offline.

## Layout

| Path | What it is |
|---|---|
| `catalog.json` | The list of available subjects. **Generated — don't edit by hand.** |
| `subjects/<id>.json` | One file per subject, with its topics and questions. |
| `build_catalog.py` | Checks every subject file and regenerates `catalog.json`. |

## Adding or updating a subject

1. Create or edit `subjects/<id>.json` (see the format below).
2. If you changed an existing subject, increase its `version` by 1. People who downloaded it will see an **Update** button.
3. Run `python3 build_catalog.py`. Fix anything it reports.
4. Commit and push both the subject file and `catalog.json`.

## Subject file format

```json
{
  "schemaVersion": 1,
  "id": "electrician",
  "name": "Electrician",
  "version": 1,
  "symbol": "bolt",
  "summary": "Electrical theory, code and safety, and wiring practice.",
  "topics": [
    { "id": "electrical-theory", "name": "Electrical Theory" }
  ],
  "questions": [
    {
      "topic": "electrical-theory",
      "prompt": "How much current flows through a 10-ohm resistor at 120 volts?",
      "answer": "12 A",
      "wrong": ["1.2 A", "120 A", "1,200 A"]
    }
  ]
}
```

| Field | Rules |
|---|---|
| `id` | Lowercase words separated by dashes. Must match the file name. Never change it after release — alarms refer to it. |
| `version` | Whole number, starting at 1. Increase it whenever the questions change. |
| `symbol` | An [SF Symbols](https://developer.apple.com/sf-symbols/) name shown next to the subject. |
| `topics` | People can turn topics on or off in the app. Topic `id`s follow the same rules as the subject `id`. |
| `questions` | At least 10. Each needs a `topic`, a `prompt`, the correct `answer`, and exactly 3 `wrong` answers. All 4 choices must be different. The app shuffles them. |

Keep prompts short (under about 110 characters) so they're easy to read on a phone first thing in the morning, and make sure exactly one answer is clearly correct.
