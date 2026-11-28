import os
from flask import Flask, jsonify, request, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configuration for the PostgreSQL database
# leon1186 = your Mac username, wine_list = the database name

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 'postgresql+psycopg://leon1186@localhost/wine_list'
)
#app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://leon1186@localhost/wine_list'

# Initialize the SQLAlchemy extension
db = SQLAlchemy(app)


# ---------- Models ----------
class Wine(db.Model):
    __tablename__ = 'wine'  # Must match your database table name
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    wine_type = db.Column(db.String(20), nullable=False)
    vintage = db.Column(db.Integer)
    prices = db.relationship('Price', backref='wine', lazy=True)


class Store(db.Model):
    __tablename__ = 'store'
    id = db.Column(db.Integer, primary_key=True)
    store_name = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    prices = db.relationship('Price', backref='store', lazy=True)


class Price(db.Model):
    __tablename__ = 'price'
    id = db.Column(db.Integer, primary_key=True)
    wine_id = db.Column(db.Integer, db.ForeignKey('wine.id'))
    store_id = db.Column(db.Integer, db.ForeignKey('store.id'))
    price = db.Column(db.Numeric(6, 2), nullable=False)


# ---------- Routes ----------
@app.route('/')
def index():
    return jsonify('Hello wine world!')


@app.route('/home')
def home():
    # Shows the web page in templates/index.html
    return render_template('index.html')


@app.route('/wines', methods=['GET'])
def get_wines():
    wines = Wine.query.all()
    wine_list = [
        {
            'id': wine.id,
            'name': wine.name,
            'wine_type': wine.wine_type,
            'vintage': wine.vintage
        }
        for wine in wines
    ]
    return jsonify(wine_list)


@app.route('/stores', methods=['GET'])
def get_stores():
    stores = Store.query.all()
    return jsonify([
        {'id': s.id, 'store_name': s.store_name, 'city': s.city}
        for s in stores
    ])


@app.route('/prices', methods=['GET'])
def all_prices():
    prices = Price.query.all()
    return jsonify([
        {
            'wine': p.wine.name,
            'store': p.store.store_name,
            'city': p.store.city,
            'price': float(p.price)
        }
        for p in prices
    ])


@app.route('/api/v1/wines/<name>')
def get_wine_by_partial_name(name):
    # Match wines whose name contains the text from the URL (ilike = ignore upper/lower case)
    wines = Wine.query.filter(Wine.name.ilike(f'%{name}%')).all()
    return jsonify([
        {'id': w.id, 'name': w.name, 'wine_type': w.wine_type, 'vintage': w.vintage}
        for w in wines
    ])


# ---------- CRUD for wines (Create, Update, Delete) ----------
@app.route('/wines', methods=['POST'])
def create_wine():
    # request.json is the JSON body the user sent
    data = request.json
    wine = Wine(name=data['name'], wine_type=data['wine_type'], vintage=data.get('vintage'))
    db.session.add(wine)     # like INSERT INTO wine ...
    db.session.commit()      # save it in Postgres
    return jsonify({'id': wine.id, 'name': wine.name, 'wine_type': wine.wine_type, 'vintage': wine.vintage}), 201


@app.route('/wines/<int:id>', methods=['PUT'])
def update_wine(id):
    wine = Wine.query.get_or_404(id)
    data = request.json
    # Only change the fields that were sent
    wine.name = data.get('name', wine.name)
    wine.wine_type = data.get('wine_type', wine.wine_type)
    wine.vintage = data.get('vintage', wine.vintage)
    db.session.commit()      # like UPDATE wine SET ... WHERE id = ...
    return jsonify({'id': wine.id, 'name': wine.name, 'wine_type': wine.wine_type, 'vintage': wine.vintage})


@app.route('/wines/<int:id>', methods=['DELETE'])
def delete_wine(id):
    wine = Wine.query.get_or_404(id)
    # Delete this wine's prices first, because price.wine_id points to it
    Price.query.filter_by(wine_id=id).delete()
    db.session.delete(wine)  # like DELETE FROM wine WHERE id = ...
    db.session.commit()
    return jsonify({'message': f'Wine {id} deleted'})


# This block should stay at the bottom of the file.
if __name__ == '__main__':
    app.run(debug=True, port=8000)
