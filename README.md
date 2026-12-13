# Python Learning Hub

Desktop Python learning platform using Tkinter and SQLite. Reconstructed from the supplied project report with AI-assisted development.

## Run locally

Requires Python 3.8 or later and Tkinter. On Linux you may need to install python3-tk.

```bash
python -m pip install -r requirements.txt
python main.py
```

## Demo accounts (local demonstration only)

| Role | Username | Password |
| --- | --- | --- |
| Student | student | Student@123 |
| Admin | admin | Admin@123 |

New students may register. These demo credentials are public and should not be used for production.

## Features

Seven modules, 89 runnable examples, 70 quiz questions, seven mini-apps, SQLite progress tracking and PNG certificates. Complete all topics and score at least 70% to unlock module certificates. The live joke app and video links require internet access.

Examples execute locally with the user's permissions, not in a security sandbox; run trusted code only. Databases and certificates are generated locally and excluded from version control.

## Tests

```bash
python test_project.py
python test_project.py --gui
```

The GUI test requires a desktop display. The live API network request has not been verified.

## Implementation note

The report contains selected snippets rather than the complete original source. The topic content, quiz wording and interface are reconstructed. UI screens are consolidated into ui/app.py; modules use editable text content and registry.py. The API uses urllib. See README.txt for further details.
