# features: persistence (JSON) • validation (email) • typing
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Optional, List
import json, re

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
CUSTOMERS_FILE = DATA_DIR / "customers.json"

@dataclass
class Customer:
    name: str
    email: str
    def key(self) -> str: return self.name.strip().lower()

_email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def _load_all() -> Dict[str, Customer]:
    if not CUSTOMERS_FILE.exists():
        _save_all({})
        return {}
    with open(CUSTOMERS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return {k: Customer(**v) for k, v in raw.items()}

def _save_all(cust: Dict[str, Customer]) -> None:
    with open(CUSTOMERS_FILE, "w", encoding="utf-8") as f:
        json.dump({k: asdict(v) for k, v in cust.items()}, f, ensure_ascii=False, indent=2)

_catalog: Dict[str, Customer] = _load_all()

def add_customer(name: str, email: str) -> bool:
    name = name.strip(); email = email.strip()
    if not name: raise ValueError("Name required")
    if not _email_re.match(email): raise ValueError("Invalid email")
    key = name.lower()
    if key in _catalog: return False
    _catalog[key] = Customer(name=name, email=email)
    _save_all(_catalog)
    return True

def get_customer(name: str) -> Optional[Customer]:
    return _catalog.get(name.strip().lower())

def list_customers() -> List[Customer]:
    return list(_catalog.values())
