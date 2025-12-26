from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from dotenv import load_dotenv  
import os
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET', 'dev-secret-key')
# If hosting on Local
load_dotenv()
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///tasks.db')
# If hosting on Neon PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = ''
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Flask-Login setup
login_manager = LoginManager(app)
login_manager.login_view = 'login'


# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    user_identifier = db.Column(db.String(100), nullable=True)

# User Loader
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# get current identifier
def get_current_identifier():
    """Returns user ID if logged in, else unique guest session ID."""
    if current_user.is_authenticated:
        return str(current_user.id)
    if 'guest_id' not in session:
        session['guest_id'] = str(uuid.uuid4())
    return session['guest_id']

# Routes
@app.route("/")
def index():
    identifier = get_current_identifier()

    tasks = Task.query.filter_by(user_identifier=identifier, completed=False).order_by(Task.date_created).all()
    completed_tasks = Task.query.filter_by(user_identifier=identifier, completed=True).order_by(Task.date_created).all()

    pending_count = len(tasks)
    completed_count = len(completed_tasks)

    return render_template("index.html", tasks=tasks, completed_tasks=completed_tasks,
                           pending_count=pending_count, completed_count=completed_count)


@app.route('/add', methods=['POST'])
def add_task():
    title = request.form.get('title', '').strip()
    if not title:
        flash("Task can't be empty", "error")
        return redirect(url_for('index'))

    identifier = get_current_identifier()
    new_task = Task(title=title, completed=False, user_identifier=identifier)
    db.session.add(new_task)
    db.session.commit()
    return redirect(url_for('index'))


@app.route('/toggle/<int:id>')
def toggle_task(id):
    task = Task.query.get_or_404(id)
    identifier = get_current_identifier()

    if task.user_identifier == identifier:
        task.completed = not task.completed
        db.session.commit()
    return redirect(url_for('index'))


@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get_or_404(id)
    identifier = get_current_identifier()

    if task.user_identifier == identifier:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for('index'))


@app.route('/edit/<int:id>', methods=['POST'])
def edit_task(id):
    task = Task.query.get_or_404(id)
    identifier = get_current_identifier()

    if task.user_identifier != identifier:
        return jsonify({'success': False, 'error': 'not allowed'}), 403

    new_title = request.form.get('title', '').strip()
    if not new_title:
        return jsonify({'success': False, 'error': "empty title"}), 400

    task.title = new_title
    db.session.commit()
    return jsonify({'success': True})

# Authentication
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered!", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        # Move guest tasks to new user
        guest_id = session.get("guest_id")
        if guest_id:
            guest_tasks = Task.query.filter_by(user_identifier=guest_id).all()
            for task in guest_tasks:
                task.user_identifier = str(new_user.id)
            session.pop("guest_id", None)
            db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)

            # Move guest tasks to user
            guest_id = session.get("guest_id")
            if guest_id:
                guest_tasks = Task.query.filter_by(user_identifier=guest_id).all()
                for task in guest_tasks:
                    task.user_identifier = str(user.id)
                session.pop("guest_id", None)
                db.session.commit()

            flash("Login successful!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password!", "danger")

    return render_template("login.html")


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('index'))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
else:
    application = app
