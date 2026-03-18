from flask import Flask, render_template, request, redirect, session
import json, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "batman-secret"

ADMIN_PASSWORD = "1234"

DATA_FILE = 'products.json'
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# ================= DATA =================
def load_products():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_products(products):
    with open(DATA_FILE, 'w') as f:
        json.dump(products, f, indent=4)


# ================= USER =================
@app.route('/')
def index():
    return render_template('index.html', products=load_products())


# ================= ADMIN LOGIN =================
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect('/admin')
        else:
            return "Wrong Password ❌"
    return render_template('admin_login.html')


# ================= ADMIN =================
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('admin'):
        return redirect('/admin_login')

    products = load_products()

    if request.method == 'POST':
        file = request.files['image']
        filename = secure_filename(file.filename)
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(path)

        products.append({
            "id": len(products) + 1,
            "name": request.form['name'],
            "price": request.form['price'],
            "desc": request.form['desc'],
            "image": '/static/uploads/' + filename
        })

        save_products(products)
        return redirect('/admin')

    return render_template('admin.html', products=products)


# ================= DELETE =================
@app.route('/delete/<int:id>')
def delete_product(id):
    products = load_products()
    products = [p for p in products if p['id'] != id]
    save_products(products)
    return redirect('/admin')


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect('/')


if __name__ == '__main__':
   app.run(host="0.0.0.0", port=5000, debug=True)