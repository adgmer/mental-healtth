# app.py

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, flash
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

from models import db, User, ChatLog, MoodRecord
from emotion_engine import detect_emotion
from gemini_client import ask_bot



# ---------------------- Flask setup ---------------------- #

app = Flask(__name__)
app.config["SECRET_KEY"] = "change_this_secret_key_in_production"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chatbot.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------- Forms ---------------------- #

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=4)])
    submit = SubmitField("Register")


class MoodForm(FlaskForm):
    mood = StringField("Mood (e.g., happy, sad, stressed)", validators=[DataRequired()])
    note = TextAreaField("Short note (optional)")
    submit = SubmitField("Save Mood")


# ---------------------- Routes ---------------------- #

@app.route("/")
def index():
    mood_form = MoodForm()
    return render_template("index.html", mood_form=mood_form)



@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash("Logged in successfully.", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password", "danger")
    return render_template("login.html", form=form)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(username=form.username.data.strip()).first()
        if existing:
            flash("Username already taken", "warning")
        else:
            user = User(
                username=form.username.data.strip(),
                password_hash=generate_password_hash(form.password.data)
            )
            db.session.add(user)
            db.session.commit()
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Get reply from Google Gemini
    bot_reply = ask_bot(user_message)

    # Detect emotion locally
    emotion = detect_emotion(user_message)

    # Tips based on emotion
    tip = ""
    if emotion in {"anxious", "stressed"}:
        tip = "Try deep breathing: inhale 4 sec, hold 4 sec, exhale 6 sec."
    elif emotion == "sad":
        tip = "Try talking with someone you trust if this feeling continues."
    elif emotion == "unknown":
        tip = "If you're in danger, please contact a trusted adult or local helpline."

    # Save chat in database
    log = ChatLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        message=user_message,
        reply=bot_reply,
        emotion=emotion
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({
        "reply": bot_reply,
        "emotion": emotion,
        "tip": tip
    })



@app.route("/mood", methods=["POST"])
@login_required
def save_mood():
    form = MoodForm()
    if form.validate_on_submit():
        mood_rec = MoodRecord(
            user_id=current_user.id,
            mood=form.mood.data.strip().lower(),
            note=form.note.data.strip() if form.note.data else None
        )
        db.session.add(mood_rec)
        db.session.commit()
        flash("Mood saved successfully.", "success")
    else:
        flash("Please enter a mood.", "danger")
    return redirect(url_for("index"))


@app.route("/mood/history")
@login_required
def mood_history():
    records = MoodRecord.query.filter_by(user_id=current_user.id)\
                              .order_by(MoodRecord.created_at.desc())\
                              .all()
    return render_template("mood_history.html", records=records)


# ---------------------- CLI helper ---------------------- #

@app.cli.command("init-db")
def init_db():
    """Initialize the SQLite database."""
    with app.app_context():
        db.create_all()
    print("Database initialized.")


# ---------------------- Entry point ---------------------- #

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
