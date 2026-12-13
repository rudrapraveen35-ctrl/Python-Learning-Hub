PYTHON LEARNING HUB
Reconstructed implementation based on the supplied project report, not the original source.

Windows / VS Code setup:
1. Extract the ZIP. Open the Python_Learning_Hub folder in VS Code.
2. Install Python 3.8+ from python.org (check Add Python to PATH during installation).
3. Open Terminal > New Terminal and run:
   python -m pip install -r requirements.txt
4. Launch:
   python main.py
   (Use py main.py on Windows if python is not recognized.)

Demo accounts (local demonstration only):
Student: student / Student@123
Admin: admin / Admin@123
New users may register their own student account.

Includes 89 runnable topic examples, 70 definition-based quiz questions, seven
mini-apps, SQLite persistence, progress, and PNG certificates. Certificates require
completion of all topics and a best quiz result >= 70%. The live joke app and video
links require internet; the remaining app works offline. Python examples execute
locally with your user's permissions, not in a security sandbox: run trusted code only.
Data and certificate folders are created automatically. Demo credentials are public
and should not be used in a production or shared deployment.

The report does not list every topic, exact quiz, or all source files. Topic content,
quiz wording, interface design and mini-apps 2 and 6 are reconstructed choices. The
UI is consolidated into ui/app.py; modules use editable text content and registry.py.
The API uses Python's standard urllib rather than the optional requests dependency.
The 70% rule is inclusive, consistent with the report's implementation section.

Run automated checks: python test_project.py
Run GUI smoke checks (requires desktop): python test_project.py --gui
