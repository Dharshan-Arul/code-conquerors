from datetime import date, datetime, time, timedelta
from functools import wraps
import os

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import (LoginManager, UserMixin, current_user, login_required,
                         login_user, logout_user)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dayflow-demo-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dayflow.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="employee")
    department = db.Column(db.String(80), nullable=False)
    designation = db.Column(db.String(80), nullable=False)
    join_date = db.Column(db.Date, nullable=False, default=date.today)
    salary = db.Column(db.Integer, nullable=False, default=0)
    avatar_color = db.Column(db.String(20), default="#6d5dfc")
    attendance = db.relationship("Attendance", backref="employee", lazy=True)
    leave_requests = db.relationship("LeaveRequest", backref="employee", lazy=True)

    @property
    def initials(self):
        return "".join(word[0] for word in self.name.split()[:2]).upper()


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    work_date = db.Column(db.Date, nullable=False, default=date.today)
    check_in = db.Column(db.DateTime, nullable=True)
    check_out = db.Column(db.DateTime, nullable=True)


class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    leave_type = db.Column(db.String(30), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.String(240), nullable=False)
    status = db.Column(db.String(20), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def days(self):
        return (self.end_date - self.start_date).days + 1


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            flash("That workspace is available to HR administrators only.", "error")
            return redirect(url_for("dashboard"))
        return view(*args, **kwargs)
    return wrapped


def today_attendance(user_id):
    return Attendance.query.filter_by(user_id=user_id, work_date=date.today()).first()


def time_greeting():
    """Return a greeting based on the server's local time."""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


@app.context_processor
def inject_helpers():
    return {"today": date.today(), "attendance_for": today_attendance, "greeting": time_greeting}


@app.route("/")
def home():
    return redirect(url_for("dashboard") if current_user.is_authenticated else url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("That email or password is incorrect.", "error")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Create a self-service employee account for a real, non-demo login flow."""
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        department = request.form.get("department", "").strip() or "General"
        if len(name) < 2 or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            flash("Please enter a name and a valid work email.", "error")
        elif len(password) < 6:
            flash("Choose a password with at least 6 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account already exists for that email. Please sign in.", "error")
        else:
            member = User(
                name=name, email=email, password_hash=generate_password_hash(password),
                role="employee", department=department, designation="Team member",
                join_date=date.today(), salary=45000, avatar_color="#0ea5a5",
            )
            db.session.add(member)
            db.session.commit()
            login_user(member)
            flash("Welcome to Dayflow—your workspace is ready.", "success")
            return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "admin":
        staff = User.query.filter_by(role="employee").all()
        present = Attendance.query.filter_by(work_date=date.today()).filter(Attendance.check_in.isnot(None)).count()
        pending = LeaveRequest.query.filter_by(status="Pending").count()
        recent = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).limit(5).all()
        checked_in = Attendance.query.filter_by(work_date=date.today()).filter(Attendance.check_in.isnot(None)).all()
        late_count = sum(1 for item in checked_in if item.check_in.time() > time(9, 45))
        attendance_rate = round((present / len(staff)) * 100) if staff else 0
        # A transparent, demo-safe score: it rewards daily participation and
        # applies small penalties for actionable lateness and pending workload.
        wellbeing_score = max(0, min(100, round(80 + attendance_rate * 0.25 - late_count * 3 - pending * 2)))
        wellbeing_label = "healthy" if wellbeing_score >= 80 else "needs a check-in"
        return render_template("dashboard.html", admin=True, staff=staff, present=present,
                               pending=pending, recent=recent, late_count=late_count,
                               wellbeing_score=wellbeing_score, wellbeing_label=wellbeing_label)
    attendance = today_attendance(current_user.id)
    leaves = LeaveRequest.query.filter_by(user_id=current_user.id).order_by(LeaveRequest.created_at.desc()).limit(4).all()
    used = sum(item.days for item in LeaveRequest.query.filter_by(user_id=current_user.id, status="Approved").all())
    recent_attendance = Attendance.query.filter(
        Attendance.user_id == current_user.id,
        Attendance.work_date >= date.today() - timedelta(days=30),
        Attendance.check_in.isnot(None),
    ).all()
    recent_late = sum(1 for item in recent_attendance if item.check_in.time() > time(9, 45))
    wellbeing_score = max(0, min(100, 95 - recent_late * 2 - (0 if attendance else 5)))
    return render_template("dashboard.html", admin=False, attendance=attendance, leaves=leaves,
                           leave_balance=max(0, 18 - used), used=used,
                           wellbeing_score=wellbeing_score)


@app.route("/employees", methods=["GET", "POST"])
@login_required
@admin_required
def employees():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if User.query.filter_by(email=email).first():
            flash("An employee with that email already exists.", "error")
        else:
            member = User(
                name=request.form["name"].strip(), email=email,
                password_hash=generate_password_hash("welcome123"), role="employee",
                department=request.form["department"].strip(), designation=request.form["designation"].strip(),
                join_date=date.today(), salary=int(request.form.get("salary") or 45000),
                avatar_color="#0ea5a5",
            )
            db.session.add(member)
            db.session.commit()
            flash("Employee added. Their starter password is welcome123.", "success")
        return redirect(url_for("employees"))
    staff = User.query.filter_by(role="employee").order_by(User.name).all()
    return render_template("employees.html", staff=staff)


@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    record = today_attendance(current_user.id)
    if request.method == "POST":
        action = request.form.get("action")
        now = datetime.now()
        if action == "in" and not record:
            db.session.add(Attendance(user_id=current_user.id, work_date=date.today(), check_in=now))
            db.session.commit()
            flash("You are checked in. Have a focused day!", "success")
        elif action == "out" and record and not record.check_out:
            record.check_out = now
            db.session.commit()
            flash("Check-out recorded. Great work today!", "success")
        return redirect(url_for("attendance"))
    if current_user.role == "admin":
        records = Attendance.query.filter_by(work_date=date.today()).order_by(Attendance.check_in.desc()).all()
        return render_template("attendance.html", admin=True, records=records, record=record)
    history = Attendance.query.filter_by(user_id=current_user.id).order_by(Attendance.work_date.desc()).limit(7).all()
    return render_template("attendance.html", admin=False, record=record, history=history)


@app.route("/leave", methods=["GET", "POST"])
@login_required
def leave():
    if request.method == "POST":
        start = datetime.strptime(request.form["start_date"], "%Y-%m-%d").date()
        end = datetime.strptime(request.form["end_date"], "%Y-%m-%d").date()
        if end < start:
            flash("Your end date needs to be on or after the start date.", "error")
        else:
            db.session.add(LeaveRequest(user_id=current_user.id, leave_type=request.form["leave_type"],
                                        start_date=start, end_date=end, reason=request.form["reason"].strip()))
            db.session.commit()
            flash("Leave request submitted for review.", "success")
        return redirect(url_for("leave"))
    requests = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all() if current_user.role == "admin" else \
        LeaveRequest.query.filter_by(user_id=current_user.id).order_by(LeaveRequest.created_at.desc()).all()
    return render_template("leave.html", requests=requests, admin=current_user.role == "admin")


@app.route("/leave/<int:request_id>/<decision>", methods=["POST"])
@login_required
@admin_required
def review_leave(request_id, decision):
    item = db.session.get(LeaveRequest, request_id)
    if not item or decision not in {"approve", "reject"}:
        return redirect(url_for("leave"))
    item.status = "Approved" if decision == "approve" else "Rejected"
    db.session.commit()
    flash(f"{item.employee.name}'s request was {item.status.lower()}.", "success")
    return redirect(url_for("leave"))


@app.route("/payroll")
@login_required
def payroll():
    staff = User.query.filter_by(role="employee").order_by(User.name).all() if current_user.role == "admin" else [current_user]
    slips = []
    for person in staff:
        base = person.salary
        hra = round(base * .18)
        allowance = round(base * .07)
        deductions = round(base * .08)
        slips.append({"person": person, "base": base, "hra": hra, "allowance": allowance,
                      "deductions": deductions, "net": base + hra + allowance - deductions})
    return render_template("payroll.html", slips=slips, admin=current_user.role == "admin")


def seed_data():
    if User.query.count():
        return
    admin = User(name="Aarav Mehta", email="admin@dayflow.demo", password_hash=generate_password_hash("demo123"),
                 role="admin", department="People Operations", designation="HR Lead", join_date=date(2023, 6, 12), salary=90000, avatar_color="#6d5dfc")
    people = [
        ("Maya Iyer", "maya@dayflow.demo", "Product", "Product Designer", 68000, "#ec6b77"),
        ("Ishaan Kapoor", "ishaan@dayflow.demo", "Engineering", "Backend Engineer", 72000, "#0ea5a5"),
        ("Nora Thomas", "nora@dayflow.demo", "Marketing", "Growth Specialist", 60000, "#f59e0b"),
        ("Rohan Das", "rohan@dayflow.demo", "Engineering", "Frontend Engineer", 70000, "#3b82f6"),
    ]
    db.session.add(admin)
    for name, email, department, designation, salary, color in people:
        db.session.add(User(name=name, email=email, password_hash=generate_password_hash("demo123"),
                            role="employee", department=department, designation=designation,
                            join_date=date(2024, 1, 15), salary=salary, avatar_color=color))
    db.session.commit()
    maya = User.query.filter_by(email="maya@dayflow.demo").first()
    ishaan = User.query.filter_by(email="ishaan@dayflow.demo").first()
    db.session.add_all([
        Attendance(user_id=maya.id, work_date=date.today(), check_in=datetime.combine(date.today(), time(9, 12))),
        Attendance(user_id=ishaan.id, work_date=date.today(), check_in=datetime.combine(date.today(), time(9, 53))),
        Attendance(user_id=maya.id, work_date=date.today() - timedelta(days=1), check_in=datetime.combine(date.today() - timedelta(days=1), time(9, 5)), check_out=datetime.combine(date.today() - timedelta(days=1), time(18, 18))),
        LeaveRequest(user_id=maya.id, leave_type="Casual leave", start_date=date.today() + timedelta(days=5), end_date=date.today() + timedelta(days=6), reason="Family celebration", status="Pending"),
        LeaveRequest(user_id=ishaan.id, leave_type="Sick leave", start_date=date.today() - timedelta(days=8), end_date=date.today() - timedelta(days=7), reason="Rest and recovery", status="Approved"),
    ])
    db.session.commit()


with app.app_context():
    db.create_all()
    seed_data()


if __name__ == "__main__":
    app.run(debug=True)
