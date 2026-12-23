# Using Student Expense Manager

Follow the [root setup instructions](../README.md) first. The paths below start in this directory.

## Daily workflow

1. Choose **Add expense** or press **N**. Enter a title, amount, category, date and payment method. A note is optional. **Split a bill** fills in your share for review before saving.
2. Compare spending recorded for the current calendar month with the entire previous month. The summary uses the server date and includes future entries within the month. It always covers the full ledger.
3. Open **Expenses** to search titles and notes or filter by category, payment method and dates. **Last month** selects the previous calendar month. Quick filters use the browser calendar. The displayed subtotal and downloads follow visible rows.
4. Use **Analytics** for category and payment breakdowns and trends. **Goals & Recurring** stores plans in this browser. Recurring items require manual logging. Budget settings, templates and goals do not travel with expense exports.

**Load sample data** inserts five real rows each time you confirm. Use a disposable database for demonstrations.

## Import and export

Import a UTF-8 CSV with a header. For example

```csv
Date,Title,Category,Amount,Note,Payment_method
2026-01-15,Lunch,Food,120.50,Canteen,Cash
2026-01-16,Bus pass,Transport,300,,UPI
```

Use UPI, Cash, Card or NetBanking. Missing payment methods default to UPI. Blank dates default to today. Invalid rows are skipped. Reimporting creates duplicates. Pin status is excluded. Treat downloaded values as text when opening untrusted data in spreadsheets.

## Configuration

Run `python src/run.py` for local development. The server listens on loopback. Set `PORT` to change port 5000, `FLASK_DEBUG=1` for local debugging only, and `SECRET_KEY` to replace the demo session key. Set `DATABASE_URL` to a SQLite URL such as `sqlite:////tmp/demo.db` or a PostgreSQL connection URL. Startup initializes the schema and adds missing payment and pin columns.

## HTTP API

| Method | Path | Result |
| --- | --- | --- |
| GET | /health | Database connectivity, 200 or 503 |
| GET | /api/categories | Accepted category names |
| GET | /api/summary | Global totals, previous_month, this_month and trends |
| GET | /api/expenses | Pinned first, then newest date and ID |
| POST | /api/expenses | Created expense with ID, 201 |
| GET, PUT, DELETE | /api/expenses/{id} | Read, replace or remove one record, 404 if missing |

List parameters are `search`, `category`, `payment_method`, `date_from`, `date_to` and `pinned=1`. Both date limits are inclusive. POST and PUT return 400 for invalid fields. Titles allow 100 characters and notes allow 200.

```sh
curl -X POST http://127.0.0.1:5000/api/expenses \
  -H 'Content-Type: application/json' \
  -d '{"title":"Lunch","category":"Food","amount":120.50,"payment_method":"Cash"}'
curl 'http://127.0.0.1:5000/api/expenses?category=Food'
```

## Docker behind a managed TLS proxy

If pip reports a certificate verification failure during the build, use a trusted CA bundle supplied by your administrator. From this directory, a Linux example is

```sh
docker build --secret id=pip_cert,src=/etc/ssl/certs/ca-certificates.crt \
  -f docker/Dockerfile -t student-expense-manager:latest .
docker compose up --no-build
```

The optional BuildKit secret is available only during dependency installation. The normal build uses the image's default trust configuration.
