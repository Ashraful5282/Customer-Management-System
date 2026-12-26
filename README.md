<<<<<<< Updated upstream
# Customer Management System

A desktop application that helps a small shop keep track of its customers, record what they buy and see who its best customers are. It is built with Python, Tkinter and SQLite, and runs locally without an internet connection or a database server.

## Features

**Customer management**
- Add, edit and delete customers (name, phone and address)
- Search by name, phone number or customer ID
- Unique phone numbers, which prevents two records sharing one number

**Purchase tracking**
- Record purchases with item, quantity, unit price and date
- View each customer’s purchase history, order count and lifetime spend

**Sales report and export**
- Total revenue and number of purchases recorded
- Top 5 customers by lifetime spend
- Export customers and sales history to CSV, which opens in Excel or Google Sheets

**Data safety checks**
- Required fields, positive whole-number quantities, non-negative prices and `YYYY-MM-DD` dates
- Confirmation before deleting a customer (their purchases are deleted too)

## How it helps

| Common problem in a shop | What the app does |
| --- | --- |
| Customer details are scattered in notebooks | Keeps them in one searchable list |
| Hard to know what someone bought before | Shows their full purchase history |
| Loyal customers go unnoticed | Ranks the top 5 by total spend |
| Totals are added up by hand | Calculates line totals and revenue automatically |
| Records are needed for accounting | Exports them to CSV |

## Tech stack

- **Language:** Python 3
- **Interface:** Tkinter (ttk)
- **Database:** SQLite
- **Libraries:** Python standard library only

## Database structure

- `customers`: `customer_id`, `name`, `address`, `phone`
- `purchases`: `purchase_id`, `customer_id`, `item_name`, `quantity`, `unit_price`, `purchase_date`

One customer can have many purchases.

## Current limitations

- Designed for a single user on one computer, with no login
- Individual purchases can’t be edited or deleted yet
- Each purchase record holds one item, so there are no multi-item invoices

## Possible future improvements

- Edit and delete purchases
- Printable invoices
- User login
- Sales reports by date range
=======
Things I got in my Mind I will Write here....

Interviewers common questions..
- tell me about yourself.
- what are you currently doing.
- why will we hire you.
- will you dedicated to our company.
- what is your salary expectation.

my doing.
- I will show them how I will dedicate to their company. (Can build a project about their company.)
- Well focused.
>>>>>>> Stashed changes
