from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your secret key'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    sales = conn.execute('SELECT s.id, p.name, s.quantity, s.total_price, s.sale_date FROM sales s JOIN products p ON s.product_id = p.id').fetchall()
    expenses = conn.execute('SELECT * FROM expenses').fetchall()
    credit_customers = conn.execute('SELECT * FROM credit_customers').fetchall()
    conn.close()

    total_inventory_value = sum(p['quantity'] * p['price'] for p in products)
    total_sales = sum(s['total_price'] for s in sales)
    total_expenses = sum(e['amount'] for e in expenses)

    return render_template('index.html',
                           products=products,
                           sales=sales,
                           expenses=expenses,
                           credit_customers=credit_customers,
                           total_inventory_value=total_inventory_value,
                           total_sales=total_sales,
                           total_expenses=total_expenses)

# ... (product routes from before) ...
@app.route('/products')
def list_products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/products/new', methods=('GET', 'POST'))
def new_product():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        quantity = int(request.form['quantity'])
        price = float(request.form['price'])

        if not name:
            flash('Name is required!')
        else:
            conn = get_db_connection()
            conn.execute('INSERT INTO products (name, description, quantity, price) VALUES (?, ?, ?, ?)',
                         (name, description, quantity, price))
            conn.commit()
            conn.close()
            return redirect(url_for('list_products'))

    return render_template('new_product.html')

@app.route('/products/<int:id>/edit', methods=('GET', 'POST'))
def edit_product(id):
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        quantity = int(request.form['quantity'])
        price = float(request.form['price'])

        if not name:
            flash('Name is required!')
        else:
            conn.execute('UPDATE products SET name = ?, description = ?, quantity = ?, price = ? WHERE id = ?',
                         (name, description, quantity, price, id))
            conn.commit()
            conn.close()
            return redirect(url_for('list_products'))

    return render_template('edit_product.html', product=product)

@app.route('/products/<int:id>/delete', methods=('POST',))
def delete_product(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM products WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Product successfully deleted!')
    return redirect(url_for('list_products'))


@app.route('/sales')
def list_sales():
    conn = get_db_connection()
    sales = conn.execute('SELECT s.id, p.name, s.quantity, s.total_price, s.sale_date FROM sales s JOIN products p ON s.product_id = p.id').fetchall()
    conn.close()
    return render_template('sales.html', sales=sales)

@app.route('/sales/new', methods=('GET', 'POST'))
def new_sale():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()

    if request.method == 'POST':
        product_id = int(request.form['product_id'])
        quantity = int(request.form['quantity'])

        product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()

        if product['quantity'] >= quantity:
            total_price = product['price'] * quantity

            conn.execute('INSERT INTO sales (product_id, quantity, total_price) VALUES (?, ?, ?)',
                         (product_id, quantity, total_price))

            new_quantity = product['quantity'] - quantity
            conn.execute('UPDATE products SET quantity = ? WHERE id = ?', (new_quantity, product_id))

            conn.commit()
            conn.close()
            return redirect(url_for('list_sales'))
        else:
            flash('Not enough stock!')

    return render_template('new_sale.html', products=products)

@app.route('/expenses')
def list_expenses():
    conn = get_db_connection()
    expenses = conn.execute('SELECT * FROM expenses').fetchall()
    conn.close()
    return render_template('expenses.html', expenses=expenses)

@app.route('/expenses/new', methods=('GET', 'POST'))
def new_expense():
    if request.method == 'POST':
        description = request.form['description']
        amount = float(request.form['amount'])

        if not description:
            flash('Description is required!')
        else:
            conn = get_db_connection()
            conn.execute('INSERT INTO expenses (description, amount) VALUES (?, ?)',
                         (description, amount))
            conn.commit()
            conn.close()
            return redirect(url_for('list_expenses'))

    return render_template('new_expense.html')

@app.route('/credit_customers')
def list_credit_customers():
    conn = get_db_connection()
    credit_customers = conn.execute('SELECT * FROM credit_customers').fetchall()
    conn.close()
    return render_template('credit_customers.html', credit_customers=credit_customers)

@app.route('/credit_customers/new', methods=('GET', 'POST'))
def new_credit_customer():
    if request.method == 'POST':
        name = request.form['name']
        amount_due = float(request.form['amount_due'])
        due_date = request.form['due_date']

        if not name:
            flash('Name is required!')
        else:
            conn = get_db_connection()
            conn.execute('INSERT INTO credit_customers (name, amount_due, due_date) VALUES (?, ?, ?)',
                         (name, amount_due, due_date))
            conn.commit()
            conn.close()
            return redirect(url_for('list_credit_customers'))

    return render_template('new_credit_customer.html')

if __name__ == '__main__':
    app.run(debug=True)
