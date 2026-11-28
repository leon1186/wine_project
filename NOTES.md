# NOTES

## Day 4 AM plan

**Product idea:** A JSON API that lists wines, the stores (locations) that sell them, and the price at each store.

**Tables (same shape as the class example)**
| Class example | Wine version | Role |
|---|---|---|
| student | wine | Primary table |
| grade | price | Bridge table (connects the other two) |
| class | store | Related table |

- One wine -> many price records
- One store -> many price records
- So wines and stores are many-to-many, through `price`.

**MVP routes**
| Method | Path | What it returns |
|---|---|---|
| GET | `/` | Hello message |
| GET | `/home` | Web page to view, add, edit and delete wines |
| GET | `/wines` | All wines |
| GET | `/stores` | All stores |
| GET | `/prices` | Every price with wine name + store name (JOIN) |
| GET | `/api/v1/wines/<name>` | Wines whose name contains `<name>` |
| POST | `/wines` | Create a wine |
| PUT | `/wines/<id>` | Update a wine |
| DELETE | `/wines/<id>` | Delete a wine (and its prices) |

**Non-goals today**
- No create/update/delete for stores and prices (those go in with psql)
- No React frontend yet (Week 3). Only a simple HTML page at `/home`
- No deployment

**Risk to watch:** Table creation order. `price` points to `wine` and `store`, so those two must exist first.

## Review notes (slop / drift / hallucination)
-
