import sqlite3
from pathlib import Path
from flask import Flask, g, jsonify, request, render_template
app = Flask(__name__)
DB = Path(__file__).with_name('inventory.db')
def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB, timeout=10)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
    return g.db
@app.teardown_appcontext
def close(error):
    conn=g.pop('db',None)
    if conn: conn.close()
def init():
    with app.app_context():
        db().executescript(Path(__file__).with_name('schema.sql').read_text())
@app.get('/')
def home(): return render_template('index.html')
@app.get('/api/products')
def products(): return jsonify([dict(r) for r in db().execute('SELECT * FROM product ORDER BY name')])
@app.route('/api/products',methods=['POST'])
@app.route('/api/products/<int:id>',methods=['PUT'])
def save(id=None):
    try:
        p=request.get_json(); name=p['name'].strip(); price=p['price_cents']; stock=p['stock']
        if not name or type(price)!=int or type(stock)!=int or min(price,stock)<0: raise ValueError()
        with db() as c:
            if id is None: id=c.execute('INSERT INTO product(name,price_cents,stock) VALUES(?,?,?)',(name,price,stock)).lastrowid
            elif not c.execute('UPDATE product SET name=?,price_cents=?,stock=? WHERE id=?',(name,price,stock,id)).rowcount: return jsonify(error='Not found'),404
        return jsonify(id=id)
    except (ValueError,TypeError,KeyError,AttributeError,sqlite3.IntegrityError): return jsonify(error='Invalid or duplicate product'),400
@app.delete('/api/products/<int:id>')
def delete(id):
    try:
        with db() as c:
            if not c.execute('DELETE FROM product WHERE id=?',(id,)).rowcount: return jsonify(error='Not found'),404
        return jsonify(ok=True)
    except sqlite3.IntegrityError: return jsonify(error='Product has sales history'),409
@app.post('/api/sales')
def sale():
    try:
        p=request.get_json(); id=p['product_id']; qty=p['quantity']; customer=p['customer_id']
        if any(type(v)!=int or v<=0 for v in (id,qty,customer)): raise ValueError()
        with db() as c:
            if not c.execute('UPDATE product SET stock=stock-? WHERE id=? AND stock>=?',(qty,id,qty)).rowcount: return jsonify(error='Insufficient stock or unknown product'),409
            c.execute('INSERT INTO sale(product_id,customer_id,quantity,unit_price_cents) SELECT id,?,?,price_cents FROM product WHERE id=?',(customer,qty,id))
        return jsonify(ok=True)
    except (ValueError,TypeError,KeyError,sqlite3.IntegrityError): return jsonify(error='Invalid sale'),400
@app.get('/api/customers')
def customers(): return jsonify([dict(r) for r in db().execute('SELECT * FROM customer ORDER BY name')])
@app.get('/api/dashboard')
def dashboard():
    c=db(); result=dict(c.execute('SELECT COUNT(*) sales,COALESCE(SUM(quantity*unit_price_cents),0) revenue_cents FROM sale').fetchone()); result.update(dict(c.execute('SELECT COUNT(*) products,COALESCE(SUM(stock),0) units FROM product').fetchone())); return jsonify(result)
if __name__=='__main__':
    init(); app.run()
