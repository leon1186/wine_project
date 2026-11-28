# Wine List API

A local Flask + PostgreSQL JSON API with CRUD for wines, and the stores and prices where they're sold.

**Quick start** (after the database is set up in Part 1):
```bash
source venv/bin/activate
python app.py
```
Then open http://127.0.0.1:8000/home for the web page, or http://127.0.0.1:8000/wines for the raw JSON.

# Project structure & how the frontend works

## Files
```
wine_project/
├── app.py              ← BACKEND (Flask)
│     ├─ config         connects to Postgres (wine_list)
│     ├─ models         Wine, Store, Price = the 3 tables as Python classes
│     └─ routes         /wines, /stores, /prices ... answer with JSON
│                       /home sends the web page
│
├── templates/          ← HTML pages (Flask renders these with render_template)
│   └── index.html      FRONTEND page: the form and the 2 tables
│
├── static/             ← files sent to the browser as-is, at /static/...
│   ├── style.css       colors and layout
│   └── script.js       JavaScript: fetch() calls to the Flask routes
│
├── README.md           setup steps and commands (this file)
├── NOTES.md            the plan and review notes
├── .gitignore          tells git to skip venv/
└── venv/               installed Python packages (not on GitHub)
```

The database `wine_list` lives inside Postgres, not in this folder:
```
wine ← price → store
```
`price` is the bridge table. One wine has many prices, and one store has many prices.

## Why there's an HTML page
Flask (`app.py`) is the **backend**. Its routes answer with **JSON** (data), not with buttons. A browser address bar can only send **GET** (read), so creating, updating or deleting needs something that can send POST, PUT and DELETE:

| Way | Who sends the request | Good for |
|---|---|---|
| `curl` in the terminal | You type it | Testing the API |
| Postman / Thunder Client | Buttons in a tool | Testing without typing |
| **`templates/index.html`** | A real user clicking buttons | Using the app like a real website |

Flask finds pages in the `templates/` folder, and `render_template('index.html')` sends the page to the browser. This keeps Python in `app.py` and HTML in its own file.

### `templates/` vs `static/`
| Folder | What goes there | How Flask uses it |
|---|---|---|
| `templates/` | HTML pages only | Rendered with `render_template()`. Can use `{{ ... }}` |
| `static/` | CSS, JavaScript, images | Sent to the browser as-is at `/static/<file>` |

CSS or JS placed in `templates/` would **not** load, because Flask doesn't serve files from that folder. `index.html` links the static files like this:
```html
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<script src="{{ url_for('static', filename='script.js') }}"></script>
```
`url_for('static', ...)` builds the correct `/static/...` link. `app.py` needs no changes, because Flask serves `static/` automatically.

This is the same pattern React will use in Week 3: a separate frontend that calls the Flask JSON routes with `fetch()`. The Flask API won't need to change.

## What's inside the frontend files
| File / part | What it does |
|---|---|
| `index.html` → `<link ... style.css>` | Loads the CSS |
| `index.html` → `<form id="wine-form">` | One form for both **Add** and **Edit**. A hidden `wine-id` field decides which. |
| `index.html` → `<tbody id="wine-rows">` | The wines table, filled by JavaScript |
| `index.html` → `<tbody id="price-rows">` | The prices table, filled by JavaScript |
| `index.html` → `<script src=... script.js>` | Loads the JavaScript. It's at the bottom so the form and tables exist first. |
| `static/style.css` | Colors, spacing, table look |
| `static/script.js` | The JavaScript functions below |

| JavaScript function (`static/script.js`) | What it does | Flask route it calls |
|---|---|---|
| `loadWines()` | Gets all wines and builds the table rows, each with Edit and Delete buttons | `GET /wines` |
| `loadPrices()` | Gets all prices, with wine and store names, and builds the price table | `GET /prices` |
| Save (the form `submit` handler) | No id means a new wine; with an id, it updates that wine | `POST /wines` or `PUT /wines/<id>` |
| `startEdit(wine)` | Copies a wine's values into the form and sets the hidden id | none (only fills the form) |
| `deleteWine(id, name)` | Asks "are you sure?", then deletes and reloads both tables | `DELETE /wines/<id>` |
| `resetForm()` | Clears the form back to "Add a wine" | none |
| `makeRow(values)` | Helper that builds one `<tr>` table row | none |

## What happens when you click "Delete"
```
1. You click Delete on "La Marca Prosecco"
        ↓
2. static/script.js         fetch('/wines/3', {method: 'DELETE'})
        ↓
3. app.py (Flask)            @app.route('/wines/<int:id>', methods=['DELETE'])
                             → db.session.delete(wine)
        ↓
4. SQLAlchemy                turns it into: DELETE FROM wine WHERE id = 3;
        ↓
5. Postgres (wine_list)      the row is gone
        ↓
6. Flask answers             {"message": "Wine 3 deleted"}
        ↓
7. static/script.js          reloads the tables, and the wine disappears from the page
```
Every action follows the same path: **page → Flask route → SQLAlchemy → Postgres → JSON back → page updates**.

## The 3 layers
| Layer | File / place | Job |
|---|---|---|
| Frontend | `templates/index.html` + `static/` | The face: what the user sees and clicks |
| Backend | `app.py` | The brain: routes, rules, talking to the database |
| Database | Postgres `wine_list` | The memory: keeps data even when Flask is off |

# Step-by-Step Setup

You type everything yourself. Do one step, check that you see the "You should see" result, then move on.

```
 wine                    price (bridge)              store
 ---------------         -------------------         ----------------
 id         SERIAL PK    id        SERIAL PK         id          SERIAL PK
 name       VARCHAR(100) wine_id   INTEGER FK  ->wine
 wine_type  VARCHAR(20)  store_id  INTEGER FK  ->store store_name VARCHAR(100)
 vintage    INTEGER      price     NUMERIC(6,2)       city       VARCHAR(50)
```

- `wine.id` connects to `price.wine_id`. One wine has many prices.
- `store.id` connects to `price.store_id`. One store has many prices.

---

## PART 1: Postgres in the terminal

### Step 1: Turn on the virtual environment
```bash
source venv/bin/activate
```
**You should see:** `(venv)` at the start of your prompt.

### Step 2: Check the packages
```bash
pip list | grep -iE "flask|sqlalchemy|psycopg"
```
**You should see:** Flask, Flask-SQLAlchemy, psycopg, psycopg-binary, SQLAlchemy.
(They're already installed in your venv.)

### Step 3: Create the database
```bash
createdb wine_list
```
**You should see:** nothing. No output means it worked.
Check it with `psql -l` and look for `wine_list` in the list.

> `psql -d wine_list -c "..."` means: connect to database **wine_list** (`-d`) and run this **command** (`-c`).

### Step 4: Create the 3 tables. Order matters!
`price` points to `wine` and `store`, so create those two first.

```bash
psql -d wine_list -c "
CREATE TABLE wine (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    wine_type VARCHAR(20) NOT NULL,
    vintage INTEGER
);"
```

```bash
psql -d wine_list -c "
CREATE TABLE store (
    id SERIAL PRIMARY KEY,
    store_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL
);"
```

```bash
psql -d wine_list -c "
CREATE TABLE price (
    id SERIAL PRIMARY KEY,
    wine_id INTEGER REFERENCES wine(id),
    store_id INTEGER REFERENCES store(id),
    price NUMERIC(6,2) NOT NULL
);"
```
**You should see:** `CREATE TABLE` after each one.

### Step 5: List the tables
```bash
psql -d wine_list -c "\dt"
```
**You should see:** 3 rows: `price`, `store`, `wine`.

### Step 6: Insert data
```bash
psql -d wine_list -c "
INSERT INTO wine (name, wine_type, vintage) VALUES
    ('Caymus Cabernet', 'red', 2021),
    ('Kim Crawford Sauvignon Blanc', 'white', 2023),
    ('La Marca Prosecco', 'sparkling', 2022);

INSERT INTO store (store_name, city) VALUES
    ('Total Wine', 'Chicago'),
    ('Costco', 'Houston'),
    ('Trader Joes', 'Miami');

INSERT INTO price (wine_id, store_id, price) VALUES
    (1, 1, 89.99),
    (1, 2, 79.99),
    (2, 1, 17.99),
    (2, 3, 15.49),
    (3, 2, 12.99);"
```
**You should see:** `INSERT 0 3`, `INSERT 0 3`, `INSERT 0 5`.

> In `(1, 2, 79.99)`, the 1 is the wine id (Caymus) and the 2 is the store id (Costco). Read it as "Caymus costs $79.99 at Costco".

### Step 7: Read the data
```bash
psql -d wine_list -c "SELECT * FROM wine;"
psql -d wine_list -c "SELECT * FROM store;"
psql -d wine_list -c "SELECT * FROM price;"
```

### Step 8: JOIN all 3 tables
```bash
psql -d wine_list -c "
SELECT w.name, s.store_name, s.city, p.price
FROM price p
JOIN wine w ON w.id = p.wine_id
JOIN store s ON s.id = p.store_id
ORDER BY p.id;"
```
**You should see:** 5 rows, each with a wine name, a store, a city and a price.
The bridge table `price` turns ids into names because of the JOINs.

---

## PART 2: Flask app (`app.py`)

Optional: save your old students version first with `cp app.py students_app.py`.

Then **erase everything in `app.py`** and type the pieces below in order.

### Step 9: Imports, config, db
```python
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configuration for the PostgreSQL database
# leon1186 = your Mac username, wine_list = the database from Step 3
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg://leon1186@localhost/wine_list'

# Initialize the SQLAlchemy extension
db = SQLAlchemy(app)
```

### Step 10: Models (one class per table)
```python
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
```
> `backref='wine'` is what lets you write `p.wine.name` later. It follows `wine_id` to the wine row, which is a JOIN done for you.

### Step 11: Routes
```python
# ---------- Routes ----------
@app.route('/')
def index():
    return jsonify('Hello wine world!')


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


# This block should stay at the bottom of the file.
if __name__ == '__main__':
    app.run(debug=True, port=8000)
```

### Step 12: Run it
```bash
python app.py
```
**You should see:** `Running on http://127.0.0.1:8000`

Open these in the browser:
| URL | You should see |
|---|---|
| http://127.0.0.1:8000/ | `"Hello wine world!"` |
| http://127.0.0.1:8000/wines | 3 wines |
| http://127.0.0.1:8000/stores | 3 stores |
| http://127.0.0.1:8000/prices | 5 prices with wine + store names |
| http://127.0.0.1:8000/api/v1/wines/cab | Caymus Cabernet |

### Step 13: Prove it's live data
In a **second terminal** (Flask keeps running in the first), run:
```bash
psql -d wine_list -c "INSERT INTO wine (name, wine_type, vintage) VALUES ('Meiomi Pinot Noir', 'red', 2022);"
```
Refresh `/wines` and the new wine appears without restarting Flask.

### Step 14: CRUD routes (Create, Update, Delete wines)
These are already at the bottom of `app.py` (look for `# ---------- CRUD for wines`). Line 1 also imports `request`, which reads the JSON you send.

| Route | Python | Same as SQL |
|---|---|---|
| `POST /wines` | `db.session.add(wine)` + `commit()` | `INSERT INTO wine ...` |
| `PUT /wines/<id>` | change fields + `commit()` | `UPDATE wine SET ... WHERE id = ...` |
| `DELETE /wines/<id>` | `db.session.delete(wine)` + `commit()` | `DELETE FROM wine WHERE id = ...` |

A browser can only do GET, so test these with `curl` in the **second terminal**:

```bash
# CREATE: add a wine
curl -X POST http://127.0.0.1:8000/wines \
  -H "Content-Type: application/json" \
  -d '{"name": "Josh Cabernet", "wine_type": "red", "vintage": 2021}'
```
**You should see:** the new wine as JSON, with its new `id`.

```bash
# UPDATE: change wine 1's vintage
curl -X PUT http://127.0.0.1:8000/wines/1 \
  -H "Content-Type: application/json" \
  -d '{"vintage": 2020}'
```
**You should see:** wine 1 with `"vintage": 2020`.

```bash
# DELETE: remove wine 3 (its prices are removed too)
curl -X DELETE http://127.0.0.1:8000/wines/3
```
**You should see:** `{"message": "Wine 3 deleted"}`

Check each change with `curl http://127.0.0.1:8000/wines` or with `psql -d wine_list -c "SELECT * FROM wine;"`.

### Step 15: Use the web page
```bash
python app.py
```
Open **http://127.0.0.1:8000/home**

```
Browser page (index.html + static/script.js)  --fetch() + JSON-->  Flask routes (app.py)  --SQLAlchemy-->  Postgres (wine_list)
```
The page calls the same routes you tested with `curl`:
| On the page | Calls |
|---|---|
| Page opens | `GET /wines` and `GET /prices` |
| Save (new wine) | `POST /wines` |
| Edit, then Save | `PUT /wines/<id>` |
| Delete | `DELETE /wines/<id>` |

Try it: add a wine, edit its vintage, delete it. After each change, check Postgres:
```bash
psql -d wine_list -c "SELECT * FROM wine;"
```

---

## Save the original generated version (lesson step 4)
GitHub can come later. A local commit with a tag is enough for now:
```bash
git init
echo "venv/" > .gitignore
echo "__pycache__/" >> .gitignore
git add .
git commit -m "Original generated version: Wine List API"
git tag generated-v1
```

---

## Postgres commands to know
| Command | What it does |
|---|---|
| `createdb wine_list` | create a database |
| `dropdb wine_list` | delete a database (start over) |
| `psql -l` | list databases |
| `psql -d wine_list` | open psql inside `wine_list` (type `\q` to leave) |
| `psql -d wine_list -c "\dt"` | list tables |
| `psql -d wine_list -c "\d wine"` | show the columns of one table |
| `CREATE TABLE ...` | make a table |
| `INSERT INTO ... VALUES ...` | add rows |
| `SELECT * FROM wine;` | read rows |
| `UPDATE wine SET vintage = 2020 WHERE id = 1;` | change a row |
| `DELETE FROM price WHERE id = 5;` | remove a row |
| `DROP TABLE price;` | delete a table |

## If something goes wrong
| Error | Fix |
|---|---|
| `connection refused` / `could not connect` | Postgres isn't running: `brew services start postgresql` |
| `database "wine_list" already exists` | Fine, skip Step 3 |
| `relation "wine" already exists` | Table already made, skip that CREATE |
| `relation "wine" does not exist` (in Flask) | Did Step 4 run? Check `psql -d wine_list -c "\dt"` |
| `role "leon1186" does not exist` | Your Postgres user is different. Run `psql -l` and look at the Owner column, then use that name in the URI |
| `ModuleNotFoundError: flask_sqlalchemy` | venv isn't active: `source venv/bin/activate` |
| Port 8000 in use | Another Flask is running. Press Ctrl+C in that terminal |
| Need to start over completely | `dropdb wine_list`, then go back to Step 3 |
