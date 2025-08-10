from flask import Flask, jsonify, request

app = Flask(__name__)

# Dummy Databases
users_db = {}
products_db = {
    "1": {"name": "Apple", "price": 30},
    "2": {"name": "Milk", "price": 50},
}
cart_db = {}
orders_db = {}

# ---------------- API GATEWAY ----------------
@app.route('/')
def home():
    return jsonify(message="Welcome to ShopSmart API Gateway!")

# ---------------- AUTHENTICATION SERVICE ----------------
@app.route('/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data['username']
    password = data['password']
    if username in users_db:
        return jsonify(error="User already exists"), 400
    users_db[username] = {"password": password, "cart": []}
    return jsonify(message="User registered successfully")

@app.route('/auth/login', methods=['POST'])
def login():
    data = request.json
    user = users_db.get(data['username'])
    if user and user['password'] == data['password']:
        return jsonify(message="Login successful")
    return jsonify(error="Invalid credentials"), 401

# ---------------- PRODUCT CATALOG SERVICE ----------------
@app.route('/products', methods=['GET'])
def get_products():
    return jsonify(products=products_db)

# ---------------- CART SERVICE ----------------
@app.route('/cart/<username>', methods=['GET', 'POST', 'DELETE'])
def manage_cart(username):
    if username not in users_db:
        return jsonify(error="User not found"), 404
    if request.method == 'GET':
        return jsonify(cart=users_db[username]['cart'])

    elif request.method == 'POST':
        item = request.json['product_id']
        users_db[username]['cart'].append(item)
        return jsonify(message="Item added to cart")

    elif request.method == 'DELETE':
        item = request.json['product_id']
        if item in users_db[username]['cart']:
            users_db[username]['cart'].remove(item)
            return jsonify(message="Item removed")
        return jsonify(error="Item not in cart")

# ---------------- USER SERVICE ----------------
@app.route('/user/<username>', methods=['GET'])
def get_user(username):
    if username in users_db:
        return jsonify(user=username)
    return jsonify(error="User not found"), 404

# ---------------- PAYMENT GATEWAY SERVICE ----------------
@app.route('/payment/<username>', methods=['POST'])
def payment(username):
    if username not in users_db:
        return jsonify(error="User not found"), 404
    cart = users_db[username]['cart']
    total = sum(products_db[pid]["price"] for pid in cart)
    orders_db[username] = {"items": cart, "total": total, "status": "Paid"}
    users_db[username]['cart'] = []
    return jsonify(message="Payment Successful", amount=total)

# ---------------- SHIPPING SERVICE ----------------
@app.route('/shipping/<username>', methods=['GET'])
def ship_order(username):
    if username not in orders_db:
        return jsonify(error="No orders found"), 404
    return jsonify(message="Order is shipped", details=orders_db[username])


# ----------------- RUN -----------------
if __name__ == '__main__':
    app.run(debug=True)