from flask import Flask, render_template, request, redirect, session, url_for, flash

app = Flask(__name__)
app.secret_key = "driveclub_secret_key"

# username: [password, balance, name, age, address, reserved_car]
accounts = { 
    "janverb": ["pass123", 100000, "Janver Bustamante", 25, "Address 1", None],
    "johnroxas": ["roxas1470", 999999, "John Francis Roxas", 35, "Address 2", None],
    "bienvcal": ["bienv6741", 676141, "III Bienvenido Calvario", 45, "Address 3", None],
    "seantum": ["tumutod2938", 150000, "Sean Tumutod", 28, "Address 4", None],
    "seanbase": ["base1247", 100000, "Sean Nathaniel Base", 32, "Address 5", None],
    "ezeklinaac": ["lin2380", 981000, "Ezekhiel Linaac", 42, "Address 6", None],
    "jaykorea": ["korea9078", 21450100, "Jay En Korea", 22, "Address 7", None],
    "sairam": ["saira1468", 4457847, "Saira Mago", 30, "Address 8", None],
    "ythan": ["montejo1001", 10000000, "Ythan Montejo", 29, "Address 9", None]
}

admin_acc = {"admin": ["adminpass", "Administrator"]}

@app.route("/")
def home():
    return render_template("homepage.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].lower().strip()
        if username in accounts or username in admin_acc:
            flash("Username already exists!")
            return redirect(url_for("register"))
        
        accounts[username] = [
            request.form["password"],
            0, 
            request.form["full_name"],
            int(request.form["age"]),
            request.form["address"],
            None 
        ]
        flash("Registration successful! Please login.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username").strip().lower()
        password = request.form.get("password").strip()

        if username in admin_acc and admin_acc[username][0] == password:
            session["admin"] = username
            return redirect(url_for("admin_dashboard"))

        if username in accounts and accounts[username][0] == password:
            session["user"] = username
            return redirect(url_for("dashboard"))
        
        flash("Invalid credentials!")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session: return redirect(url_for("login"))
    username = session["user"]
    return render_template("dashboard.html", username=username, user=accounts[username])

@app.route("/admin_dashboard")
def admin_dashboard():
    if "admin" not in session: return redirect(url_for("login"))
    return render_template("admin_dashboard.html", users=accounts)

@app.route("/edit/<username>", methods=["GET", "POST"])
def edit_user(username):
    is_admin = "admin" in session
    is_own_profile = session.get("user") == username

    if not (is_admin or is_own_profile):
        flash("Unauthorized access!")
        return redirect(url_for("home"))

    if request.method == "POST":
        accounts[username][0] = request.form.get("password")
        accounts[username][2] = request.form.get("full_name")
        accounts[username][4] = request.form.get("address")

        
        if is_admin:
            accounts[username][1] = int(request.form.get("balance"))
            accounts[username][3] = int(request.form.get("age"))
        
        flash("Profile updated successfully!")
        return redirect(url_for("admin_dashboard" if is_admin else "dashboard"))

    return render_template("edit_user.html", username=username, user=accounts[username], is_admin=is_admin)

@app.route("/reserve", methods=["POST"])
def reserve():
    if "user" in session:
        accounts[session["user"]][5] = request.form.get("car")
        flash("Car reserved!")
    return redirect(url_for("dashboard"))

@app.route("/terminate", methods=["POST"])
def terminate():
    if "admin" in session:
        username = request.form.get("username")
        if username in accounts:
            del accounts[username]
            flash(f"User {username} deleted.")
    return redirect(url_for("admin_dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)