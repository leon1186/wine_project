# Database Schema: `wine_list`

## Relationship map

```mermaid
erDiagram
    WINE ||--o{ PRICE : "has many"
    STORE ||--o{ PRICE : "has many"

    WINE {
        SERIAL id PK
        VARCHAR(100) name "NOT NULL"
        VARCHAR(20) wine_type "NOT NULL"
        INTEGER vintage
    }
    PRICE {
        SERIAL id PK
        INTEGER wine_id FK "-> wine.id"
        INTEGER store_id FK "-> store.id"
        NUMERIC(6_2) price "NOT NULL"
    }
    STORE {
        SERIAL id PK
        VARCHAR(100) store_name "NOT NULL"
        VARCHAR(50) city "NOT NULL"
    }
```

The same map in plain text:

```
        wine                         price (bridge)                    store
 ┌──────────────────────┐      ┌───────────────────────┐      ┌──────────────────────┐
 │ id         SERIAL PK │──┐   │ id        SERIAL PK   │   ┌──│ id         SERIAL PK │
 │ name       VARCHAR   │  └──<│ wine_id   INTEGER FK  │   │  │ store_name VARCHAR   │
 │ wine_type  VARCHAR   │      │ store_id  INTEGER FK  │>──┘  │ city       VARCHAR   │
 │ vintage    INTEGER   │      │ price     NUMERIC(6,2)│      └──────────────────────┘
 └──────────────────────┘      └───────────────────────┘
      PRIMARY TABLE                  LINK TABLE                   RELATED TABLE

 ──<   "one to many"   (one wine  -> many price rows)
 >──   "many to one"   (many price rows -> one store)
```

## Relationship summary
- **`wine.id` connects to `price.wine_id`.** One wine can have many price records (sold at several stores).
- **`store.id` connects to `price.store_id`.** One store can have many price records (sells several wines).
- `wine` and `store` **don't connect directly**. They connect through `price`.
- So wines and stores are **many-to-many**: one wine is sold at many stores, and one store sells many wines.

This is the same shape as the class example:

| Class example | Wine project | Role |
|---|---|---|
| student | **wine** | Primary table |
| grade | **price** | Link (bridge) table |
| class | **store** | Related table |

## Columns
### `wine`
| Column | Type | Rules | Meaning |
|---|---|---|---|
| id | SERIAL | PRIMARY KEY | Auto number 1, 2, 3... |
| name | VARCHAR(100) | NOT NULL | Wine name |
| wine_type | VARCHAR(20) | NOT NULL | red / white / rose / sparkling |
| vintage | INTEGER | can be empty | Year |

### `store`
| Column | Type | Rules | Meaning |
|---|---|---|---|
| id | SERIAL | PRIMARY KEY | Auto number |
| store_name | VARCHAR(100) | NOT NULL | Store name |
| city | VARCHAR(50) | NOT NULL | Location |

### `price` (bridge)
| Column | Type | Rules | Meaning |
|---|---|---|---|
| id | SERIAL | PRIMARY KEY | Auto number |
| wine_id | INTEGER | FOREIGN KEY → `wine.id` | Which wine |
| store_id | INTEGER | FOREIGN KEY → `store.id` | Which store |
| price | NUMERIC(6,2) | NOT NULL | Amount, up to 9999.99 |

## Example: how the rows link
```
wine                         price                              store
id | name                    id | wine_id | store_id | price    id | store_name  | city
 1 | Caymus Cabernet  ◄────   1 |    1    |    1     | 89.99 ──► 1 | Total Wine  | Chicago
 1 | Caymus Cabernet  ◄────   2 |    1    |    2     | 79.99 ──► 2 | Costco      | Houston
 2 | Kim Crawford SB  ◄────   3 |    2    |    1     | 17.99 ──► 1 | Total Wine  | Chicago
 2 | Kim Crawford SB  ◄────   4 |    2    |    3     | 15.49 ──► 3 | Trader Joes | Miami
 3 | La Marca Prosecco ◄───   5 |    3    |    2     | 12.99 ──► 2 | Costco      | Houston
```
Read price row 2 as: "Caymus Cabernet costs $79.99 at Costco, Houston."

## Rules the relationships create
| Rule | Why |
|---|---|
| Create `wine` and `store` **before** `price` | `price` points to them |
| Insert wines and stores **before** prices | A price needs an existing `wine_id` and `store_id` |
| Deleting a wine deletes its prices first | `app.py` does this in `DELETE /wines/<id>` |
| A price with `store_id = 99` is refused | Postgres checks the foreign key |

## In Python (`app.py`)
```python
class Wine(db.Model):
    prices = db.relationship('Price', backref='wine', lazy=True)   # wine.prices -> list of Price

class Store(db.Model):
    prices = db.relationship('Price', backref='store', lazy=True)  # store.prices -> list of Price

class Price(db.Model):
    wine_id = db.Column(db.Integer, db.ForeignKey('wine.id'))      # p.wine  -> the Wine
    store_id = db.Column(db.Integer, db.ForeignKey('store.id'))    # p.store -> the Store
```

## The JOIN that uses the map
```sql
SELECT w.name, s.store_name, s.city, p.price
FROM price p
JOIN wine  w ON w.id = p.wine_id
JOIN store s ON s.id = p.store_id;
```
