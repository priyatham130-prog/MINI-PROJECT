# Virtual Interview Platform

A small web app for practising interviews. A candidate records video answers to four
questions, the answers are scored, and an admin can see every user, booking and
submission in one place.

Built as a college mini project with Flask, SQLite and plain JavaScript.
![The interview screen](screenshot.png)


## What it does

- Four standard interview questions shown on the interview screen
- Record a video answer in the browser with the webcam and microphone, or type the answer
- On submit, the app stores the answer and returns a score, a sentiment, a confidence
  figure and how many of the expected keywords were used
- Report screen shows that evaluation straight after submitting
- Schedule screen books a slot with an interviewer id, date and time
- Admin panel lists all users, all interviews and all bookings
- Role switch between candidate and admin

## Stack

- **Flask** for the server and routes
- **SQLite** through Python's `sqlite3` module, no ORM
- **Vanilla JavaScript** for the frontend, `MediaRecorder` for the video capture
- **HTML and CSS** templates in `templates/` and `static/`

## Running it

```bash
pip install flask
python app.py
```

Then open http://127.0.0.1:5000

The database and the default accounts are created on first run. There is no login
screen: the app signs you in as the default candidate so the demo works immediately.
`admin` and `candidate` both exist with the password `dummy`.

## Files

- `app.py` - database setup, the scoring function and every route
- `templates/index.html` - the single page with all five sections
- `static/script.js` - section switching, recording, fetch calls, admin tables
- `static/style.css` - styling
- `database/` - the SQLite file, created at runtime

## Routes

- `GET /` - the page
- `GET /switch_role?role=candidate|admin` - changes the role in the session
- `POST /schedule_interview` - interviewer id, date, time
- `POST /submit_interview` - multipart, takes the video file and the typed answers, returns the evaluation
- `GET /admin_data` - users, schedules and interviews as JSON, admin only

## How the score is worked out

Worth being straight about this: `evaluate_interview()` is a rule-based stand-in, not a
model. The score is the number of words times two, capped at 100. Sentiment and
confidence are random values. Keywords counts how many of "team", "leadership",
"problem" and "skill" appear.

It was enough to show the flow end to end without a paid API. The obvious next step is
to send the transcript to a language model and ask for structured feedback, which is
what the project would need to be genuinely useful.

## What I would change for real use

- Hash passwords with `werkzeug.security` instead of storing them as plain text
- Read `app.secret_key` from an environment variable rather than hard-coding it
- Remove the auto-login and the default accounts, and add a real login page
- Keep uploaded videos outside the repository, and delete them after scoring
- Replace the random sentiment and confidence with real analysis
- Move the SQLite calls behind small helper functions instead of opening a connection in every route

## Keeping the database and the videos out of the repository

The SQLite file and the recorded videos are runtime data, not source. They should not be
committed. Create a file named `.gitignore` in the project root with these lines:

```
__pycache__/
*.pyc
.env
database/*.db
videos/
```

Then remove the copies that are already on GitHub, once:

```bash
git rm -r --cached videos database
git commit -m "Stop tracking the database and uploaded videos"
git push
```

The files stay on your computer, they just stop being part of the repository. If you would
rather not use the terminal, delete them from the repository on github.com instead, one
file at a time, and commit that from the browser.
