from flask import Flask, render_template, request, redirect, url_for, session, g, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "dpd.db"

app = Flask(__name__)
app.secret_key = "dev-secret-dpd-journals-educational"

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(str(DB_PATH))
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    with app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))
    db.commit()

def current_user():
    if "user_id" in session:
        db = get_db()
        user = db.execute("SELECT id, username, email FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        return user
    return None

@app.route("/")
def index():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    recent = db.execute("SELECT * FROM reviews ORDER BY created_at DESC LIMIT 3").fetchall()
    return render_template("index.html", products=products, recent=recent, user=current_user())

@app.route("/product/<int:pid>")
def product(pid):
    db = get_db()
    p = db.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    if not p:
        return "Product not found", 404
    return render_template("product.html", p=p, user=current_user())

@app.route("/about")
def about():
    return render_template("about.html", user=current_user())

@app.route("/reviews")
def reviews():
    db = get_db()
    reviews = db.execute("SELECT * FROM reviews ORDER BY created_at DESC").fetchall()
    return render_template("reviews.html", reviews=reviews, user=current_user())

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        if not username or not email or not password:
            flash("All fields required.")
            return redirect(url_for("signup"))
        db = get_db()
        exists = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if exists:
            flash("Email already registered.")
            return redirect(url_for("signup"))
        pw_hash = generate_password_hash(password)
        db.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                   (username, email, pw_hash))
        db.commit()
        flash("Account created. Please log in.")
        return redirect(url_for("login"))
    return render_template("signup.html", user=current_user())

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            flash("Logged in successfully.")
            return redirect(url_for("index"))
        flash("Invalid credentials.")
        return redirect(url_for("login"))
    return render_template("login.html", user=current_user())

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("index"))

@app.route("/cart/add/<int:pid>", methods=["POST"])
def add_to_cart(pid):
    qty = int(request.form.get("quantity", 1))
    cart = session.get("cart", {})
    cart[str(pid)] = cart.get(str(pid), 0) + qty
    session["cart"] = cart
    flash("Added to cart.")
    return redirect(url_for("index"))

@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    db = get_db()
    items = []
    total = 0
    for pid, qty in cart.items():
        p = db.execute("SELECT * FROM products WHERE id = ?", (int(pid),)).fetchone()
        if p:
            items.append({"product": p, "qty": qty, "subtotal": p["price"] * qty})
            total += p["price"] * qty
    return render_template("cart.html", items=items, total=total, user=current_user())

@app.route("/checkout", methods=["GET","POST"])
def checkout():
    user = current_user()
    if not user:
        flash("Please log in to checkout.")
        return redirect(url_for("login"))
    cart = session.get("cart", {})
    if not cart:
        flash("Your cart is empty.")
        return redirect(url_for("index"))
    db = get_db()
    items = []
    total = 0
    for pid, qty in cart.items():
        p = db.execute("SELECT * FROM products WHERE id = ?", (int(pid),)).fetchone()
        if p:
            items.append({"product": p, "qty": qty, "subtotal": p["price"] * qty})
            total += p["price"] * qty
    if request.method == "POST":
        name = request.form["name"].strip()
        address_line = request.form["address_line"].strip()
        city = request.form["city"].strip()
        state = request.form["state"].strip()
        postal_code = request.form["postal_code"].strip()
        country = request.form["country"].strip()
        if not all([name, address_line, city, postal_code, country]):
            flash("Please complete the address form.")
            return redirect(url_for("checkout"))
        cur = db.execute("INSERT INTO orders (user_id, name, address_line, city, state, postal_code, country, total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (user["id"], name, address_line, city, state, postal_code, country, total))
        order_id = cur.lastrowid
        for it in items:
            db.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                       (order_id, it["product"]["id"], it["qty"], it["product"]["price"]))
        db.commit()
        session.pop("cart", None)
        flash(f"Order placed (id={order_id}). Thanks for supporting DPD Journals!")
        return redirect(url_for("index"))
    return render_template("checkout.html", items=items, total=total, user=user)

if __name__ == "__main__":
    if not DB_PATH.exists():
        with app.app_context():
            init_db()
    app.run(debug=True, port=5000)
