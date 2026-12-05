# Phishing Awareness Simulation Using Social Engineering Techniques

A local Flask classroom demonstration using a fictional service called **Northstar**.

## Included flow

1. Admin creates unique participant links.
2. Admin opens an email preview and manually sends the sample message through Gmail, only to participants who have been informed and agreed to participate.
3. Participant opens the simulation notice.
4. **Review Notice** opens a fictional Northstar sign-in demonstration page.
5. **Report Suspicious Message** records a report and opens the awareness feedback page directly.
6. Submitting the demo sign-in form records only an `attempted_entry` event and then opens the awareness feedback page.
7. Admin can inspect the event log and export CSV results.

## Privacy and safety

- Northstar is fictional; this project does not imitate Google, Instagram, a bank, or another real service.
- The app does not send emails. The email preview is a template for a consent-based classroom exercise.
- The sign-in form values are not read, transmitted, or stored by the server. Only the fact that the form was submitted is recorded.
- Use only in an instructor-approved, controlled exercise with informed participants. Do not publish participant links or expose the app to the public internet.
- Links generated on `127.0.0.1` work only on the same computer. For a classroom on a private lab network, follow instructor/network administrator guidance and use a private network address; do not expose it publicly.

## Install and run (Windows)

1. Extract this ZIP.
2. Open Command Prompt in the extracted `Phishing_Awareness_Simulation_Fresh` folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the application:

   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.
6. Admin login: `admin` / `ChangeMe123!`

## Important

This is a student demonstration, not a production authentication system. Change the demo admin password and secret key before any use beyond a local classroom demo. The database file `simulation.db` is created automatically when the app starts.



## Developer
**Shaikh Md Marup Yunush Ali**