# features: persistence (JSON) • richer data model (SKU/category/price/stock) • validation • search • typing
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional
import json, re

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
PRODUCTS_FILE = DATA_DIR / "products.json"

VALID_CATEGORIES = {"Grocery", "Beverage", "Electronics", "Home", "Stationery"}

@dataclass
class Product:
    sku: str
    name: str
    category: str
    price: float
    stock: int
    def key(self) -> str: return self.sku.strip().upper()

def _load_all() -> Dict[str, Product]:
    if not PRODUCTS_FILE.exists():
        _save_all({})
        return {}
    with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return {k: Product(**v) for k, v in raw.items()}

def _save_all(prod: Dict[str, Product]) -> None:
    with open(PRODUCTS_FILE, "w", encoding="utf-8") as f:
        json.dump({k: asdict(v) for k, v in prod.items()}, f, ensure_ascii=False, indent=2)

_catalog: Dict[str, Product] = _load_all()

def _val_sku(sku: str) -> str:
    sku = sku.strip().upper()
    if not re.fullmatch(r"[A-Z0-9\-]{3,20}", sku): raise ValueError("Bad SKU")
    return sku

def _val_name(name: str) -> str:
    name = name.strip()
    if not (1 <= len(name) <= 60): raise ValueError("Bad name")
    return name

def _val_cat(cat: str) -> str:
    cat = cat.strip().title()
    if cat not in VALID_CATEGORIES: raise ValueError("Bad category")
    return cat

def _val_price(price: float) -> float:
    p = float(price)
    if p < 0: raise ValueError("Neg price")
    return round(p, 2)

def _val_stock(stock: int) -> int:
    s = int(stock)
    if s < 0: raise ValueError("Neg stock")
    return s

# CRUD
def list_products() -> List[Product]:
    return list(_catalog.values())

def get_by_sku(sku: str) -> Optional[Product]:
    return _catalog.get(_val_sku(sku))

def search_by_name(q: str) -> List[Product]:
    q = q.strip().lower()
    return [p for p in _catalog.values() if q in p.name.lower()]

def add_product(sku: str, name: str, category: str, price: float, stock: int) -> None:
    sku = _val_sku(sku)
    if sku in _catalog: raise ValueError("Exists")
    p = Product(sku=sku, name=_val_name(name), category=_val_cat(category),
                price=_val_price(price), stock=_val_stock(stock))
    _catalog[sku] = p
    _save_all(_catalog)

def update_product(sku: str, *, name: Optional[str]=None, category: Optional[str]=None,
                   price: Optional[float]=None, stock: Optional[int]=None) -> None:
    sku = _val_sku(sku)
    p = _catalog.get(sku)
    if not p: raise ValueError("Not found")
    if name is not None:     p.name = _val_name(name)
    if category is not None: p.category = _val_cat(category)
    if price is not None:    p.price = _val_price(price)
    if stock is not None:    p.stock = _val_stock(stock)
    _save_all(_catalog)

def remove_product(sku: str) -> None:
    sku = _val_sku(sku)
    if sku not in _catalog: raise ValueError("Not found")
    del _catalog[sku]
    _save_all(_catalog)

def adjust_stock(sku: str, delta: int) -> int:
    sku = _val_sku(sku)
    p = _catalog.get(sku)
    if not p: raise ValueError("Not found")
    new_stock = p.stock + int(delta)
    if new_stock < 0: raise ValueError("Insufficient stock")
    p.stock = new_stock
    _save_all(_catalog)
    return p.stock

def price_of(sku: str) -> float:
    p = get_by_sku(sku)
    if not p: raise ValueError("Not found")
    return p.price

def seed_demo_products() -> None:
    if _catalog: return
    demo = [
        ("E-LAP14","Laptop 14\"","Electronics",28000.00, 6),
        ("E-MOUWL","Mouse Wireless","Electronics",600.00, 40),
        ("G-APPLE","Apple (1kg)","Grocery",45.00,120),
        ("G-BANAN","Banana (1kg)","Grocery",32.00,110),
        ("B-WATER","Water 1.5L","Beverage",8.00,200),
        ("H-LAMP1","LED Lamp","Home",150.00,50),
        ("S-NOTEA","Notebook A5","Stationery",25.00,300),
        ("S-PENGL","Gel Pen","Stationery",10.00,500),
        ("G-COFB1","Coffee Beans 1kg","Grocery",320.00,30),
        ("B-TEA20","Green Tea 200g","Beverage",140.00,35),
    ]
    for sku, name, cat, price, stock in demo:
        add_product(sku, name, cat, price, stock)
