# features: search • receipts to file • uses persistence from modules
from products import (
    list_products, add_product, update_product, remove_product,
    get_by_sku, search_by_name, adjust_stock, price_of, seed_demo_products
)
from customers import add_customer, list_customers, get_customer
from billing import compute_bill
from pathlib import Path
from datetime import datetime

def menu():
    print("\n=== Store Pro ===")
    print("1) List products")
    print("2) Search products")
    print("3) Add product")
    print("4) Update product")
    print("5) Remove product")
    print("6) Adjust stock")
    print("7) List customers")
    print("8) Add customer")
    print("9) Create order (receipt + save)")
    print("0) Exit")

def print_products(items):
    if not items:
        print("No products."); return
    print("\nSKU".ljust(10), "Name".ljust(22), "Category".ljust(12), "Price".rjust(8), "Stock".rjust(8))
    print("-"*64)
    for p in items:
        print(p.sku.ljust(10), p.name.ljust(22), p.category.ljust(12), f"{p.price:>8.2f}", f"{p.stock:>8}")

def do_list(): print_products(list_products())

def do_search():
    q = input("Search name contains: ").strip()
    print_products(search_by_name(q))

def do_add():
    try:
        sku = input("SKU: "); name = input("Name: ")
        category = input("Category (Grocery/Beverage/Electronics/Home/Stationery): ")
        price = float(input("Price: ")); stock = int(input("Stock: "))
        add_product(sku, name, category, price, stock); print("Added ✔")
    except Exception as e: print("Error:", e)

def do_update():
    try:
        sku = input("SKU to update: ")
        name = input("New name (blank=skip): ").strip()
        category = input("New category (blank=skip): ").strip()
        price_in = input("New price (blank=skip): ").strip()
        stock_in = input("New stock (blank=skip): ").strip()
        update_product(sku, name=name or None, category=category or None,
                       price=float(price_in) if price_in else None,
                       stock=int(stock_in) if stock_in else None)
        print("Updated ✔")
    except Exception as e: print("Error:", e)

def do_remove():
    try:
        sku = input("SKU to remove: ")
        remove_product(sku); print("Removed ✔")
    except Exception as e: print("Error:", e)

def do_adjust():
    try:
        sku = input("SKU: "); delta = int(input("Adjust by (+/-): "))
        print("New stock:", adjust_stock(sku, delta))
    except Exception as e: print("Error:", e)

def print_customers():
    items = list_customers()
    if not items: print("No customers."); return
    print("\nName".ljust(20), "Email"); print("-"*40)
    for c in items: print(c.name.ljust(20), c.email)

def do_add_customer():
    try:
        name = input("Customer name: "); email = input("Customer email: ")
        ok = add_customer(name, email)
        print("Customer added ✔" if ok else "Customer already exists.")
    except Exception as e: print("Error:", e)

def do_order():
    cust = input("Customer name (Enter to skip): ").strip()
    if cust and not get_customer(cust): print("Customer not found. (Add via option 8)")
    cart = {}; print("Add items by SKU (type 'done' when finished).")
    while True:
        sku = input("SKU (or 'done'): ").strip()
        if sku.lower() == "done": break
        prod = get_by_sku(sku)
        if not prod: print("Not found."); continue
        try: qty = int(input(f"Qty for {prod.name}: ").strip())
        except ValueError: print("Enter a number."); continue
        if qty <= 0: print("Qty must be > 0"); continue
        if qty > prod.stock: print(f"Not enough stock (avail {prod.stock})."); continue
        cart[prod.sku] = cart.get(prod.sku, 0) + qty
    if not cart: print("Empty order."); return

    price_lookup = {p.sku: p.price for p in list_products()}
    coupon = input("Coupon (SAVE10/VIP5) or Enter: ").strip() or None
    bill = compute_bill(cart, price_lookup, coupon)

    print("\n--- RECEIPT ---")
    for sku, qty, unit, line in bill["lines"]:
        name = get_by_sku(sku).name
        print(f"{name} ({sku}) x {qty} @ {unit:.2f} = {line:.2f}")
    print("-"*32)
    print(f"Subtotal:        {bill['subtotal']:.2f}")
    print(f"Discount:       -{bill['discount_amount']:.2f}")
    print(f"Tax:            +{bill['tax']:.2f}")
    print(f"TOTAL:           {bill['total']:.2f}")

    for sku, qty in cart.items(): adjust_stock(sku, -qty)
    print("Stock updated ✔")

    receipts_dir = (Path(__file__).parent / "data" / "receipts")
    receipts_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    receipt_file = receipts_dir / f"receipt-{ts}.txt"
    with open(receipt_file, "w", encoding="utf-8") as f:
        f.write("--- RECEIPT ---\n")
        for sku, qty, unit, line in bill["lines"]:
            name = get_by_sku(sku).name
            f.write(f"{name} ({sku}) x {qty} @ {unit:.2f} = {line:.2f}\n")
        f.write("-"*32 + "\n")
        f.write(f"Subtotal:        {bill['subtotal']:.2f}\n")
        f.write(f"Discount:       -{bill['discount_amount']:.2f}\n")
        f.write(f"Tax:            +{bill['tax']:.2f}\n")
        f.write(f"TOTAL:           {bill['total']:.2f}\n")
    print("Receipt saved →", receipt_file)

def main():
    seed_demo_products()
    while True:
        menu()
        choice = input("Choose: ").strip()
        if   choice == "1": do_list()
        elif choice == "2": do_search()
        elif choice == "3": do_add()
        elif choice == "4": do_update()
        elif choice == "5": do_remove()
        elif choice == "6": do_adjust()
        elif choice == "7": print_customers()
        elif choice == "8": do_add_customer()
        elif choice == "9": do_order()
        elif choice == "0": print("Bye!"); break
        else: print("Invalid choice")

if __name__ == "__main__":
    main()
