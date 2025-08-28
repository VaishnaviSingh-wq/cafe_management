from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cafe.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# Models
class Menu(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)

    menu_item = db.relationship('Menu')

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    total = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('OrderItem', backref='order', lazy=True)

# Routes

@app.route("/")
def dashboard():
    menu_items = Menu.query.all()
    orders = Order.query.all()

    total_revenue = sum(order.total for order in orders if order.total is not None)

    return render_template(
        "dashboard.html",
        total_menu_items=len(menu_items),
        total_orders=len(orders),
        total_revenue=total_revenue,
    )

@app.route("/orders")
def orders():
    orders = Order.query.all()
    return render_template("orders.html", orders=orders)

@app.route("/orders/new", methods=["GET", "POST"])
def new_order():
    menu_items = Menu.query.all()
    if request.method == "POST":
        customer_name = request.form["customer_name"]
        quantities = {int(key.split("_")[1]): int(val) for key, val in request.form.items() if key.startswith("quantity_")}

        order = Order(customer_name=customer_name)
        db.session.add(order)
        db.session.commit()

        total = 0
        for menu_id, qty in quantities.items():
            if qty > 0:
                menu_item = Menu.query.get(menu_id)
                order_item = OrderItem(order_id=order.id, menu_item_id=menu_id, quantity=qty)
                db.session.add(order_item)
                total += menu_item.price * qty

        order.total = total
        db.session.commit()

        return redirect(url_for("orders"))

    return render_template("new_order.html", menu_items=menu_items)

@app.route("/menu")
def menu():
    menu_items = Menu.query.all()
    return render_template("menu.html", menu_items=menu_items)

@app.route("/menu/add", methods=["GET", "POST"])
def add_menu():
    if request.method == "POST":
        name = request.form["name"]
        price = float(request.form["price"])
        menu_item = Menu(name=name, price=price)
        db.session.add(menu_item)
        db.session.commit()
        return redirect(url_for("menu"))

    return render_template("add_menu.html")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
