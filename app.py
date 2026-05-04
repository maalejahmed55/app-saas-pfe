from flask import Flask, redirect, url_for, request, session, render_template
from msal import ConfidentialClientApplication
from dotenv import load_dotenv
import os, uuid, datetime

load_dotenv()

app = Flask(__name__)
app.secret_key = "pfe-soc-secret-key-2024-fixed"  # clé fixe pour éviter reset session

# --- Lecture depuis variables d'environnement ---
CLIENT_ID     = os.environ.get("CLIENT_ID")
CLIENT_SECRET = os.environ.get("CLIENT_SECRET")
TENANT_ID     = os.environ.get("TENANT_ID")
REDIRECT_URI  = os.environ.get("REDIRECT_URI")
# ------------------------------------------------

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES    = ["User.Read"]

def msal_app():
    return ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )

@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login")
def login():
    url = msal_app().get_authorization_request_url(
        SCOPES,
        state=str(uuid.uuid4()),
        redirect_uri=REDIRECT_URI
    )
    return redirect(url)

@app.route("/auth/callback")
def callback():
    result = msal_app().acquire_token_by_authorization_code(
        request.args.get("code"),
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    if "id_token_claims" in result:
        session["user"] = {
            "name":  result["id_token_claims"].get("name"),
            "email": result["id_token_claims"].get("preferred_username")
        }
        return redirect(url_for("dashboard"))
    return "Erreur authentification", 401

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    print(f"[ACTIVITY] user={session['user']['email']} "
          f"action=VIEW_DASHBOARD "
          f"time={datetime.datetime.utcnow().isoformat()}")
    return render_template("home.html", user=session["user"])

@app.route("/activity")
def activity():
    if "user" not in session:
        return "", 401
    print(f"[ACTIVITY] user={session['user']['email']} "
          f"section={request.args.get('section')} "
          f"time={datetime.datetime.utcnow().isoformat()}")
    return "", 200

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
