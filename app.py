from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # ← обязательно
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "database.db")}'
db = SQLAlchemy(app)


class user(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(80), nullable=False)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        uname = request.form["uname"]
        passw = request.form["passw"]
        login = user.query.filter_by(username=uname, password=passw).first()
        if login is not None:
            return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        uname = request.form['uname'].strip()
        mail = request.form['mail'].strip()
        passw = request.form['passw']

        # 🔒 Серверная валидация
        if not uname:
            return "Имя пользователя обязательно", 400
        if not mail or '@' not in mail:
            return "Некорректный email", 400
        if not passw or len(passw) < 6:
            return "Пароль должен быть не короче 6 символов", 400

        # Проверка, не занят ли email или username
        if user.query.filter_by(email=mail).first():
            return "Email уже зарегистрирован", 400

        new_user = user(username=uname, email=mail, password=passw)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("register.html")


if __name__ == "__main__":
    with app.app_context():  # ← ключевое исправление
        db.create_all()
    app.run(debug=True)