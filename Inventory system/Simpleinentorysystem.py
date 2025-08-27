from collections import deque
import heapq
import time

# =========================
# Linked List Ledger
# =========================
class LedgerNode:
    def __init__(self, entry):
        self.entry = entry
        self.next = None

class Ledger:
    def __init__(self):
        self.head = None
        self.tail = None

    def add(self, entry):
        node = LedgerNode(entry)
        if not self.head:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node

    def show(self):
        print("\n--- TRANSACTION LEDGER ---")
        if not self.head:
            print("(empty)")
        else:
            i, n = 1, self.head
            while n:
                print(f"{i}. {n.entry}")
                i += 1
                n = n.next
        print("---------------------------\n")

# =========================
# Inventory
# =========================
inventory = [
    [1, "Shirt", 25, 300.00, False],
    [2, "Jeans", 20, 600.00, False],
    [3, "Jacket", 15, 1000.00, False],
    [4, "Sneakers", 18, 800.00, False],
    [5, "Casual Outfit", 0, 0.0, True],
]

composite_components = {5: [(1,1),(2,1),(4,1)]}
ledger = Ledger()
order_queue = deque()
backorder_heap = []
truck_stack = []

# =========================
# Utilities
# =========================
def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")

def find_row_by_id(pid):
    for row in inventory:
        if row[0] == pid:
            return row
    return None

def print_inventory():
    print("\n=== INVENTORY ===")
    print(f"{'ID':<4} {'Name':<15} {'Stock':<7} {'Price':<10} {'Composite'}")
    for row in inventory:
        print(f"{row[0]:<4} {row[1]:<15} {row[2]:<7} {row[3]:<10.2f} {row[4]}")
    print("================\n")

# =========================
# Composite Cost (Recursion)
# =========================
def composite_cost(pid, seen=None):
    if seen is None:
        seen = set()
    if pid in seen:
        raise ValueError("Cycle detected")
    seen.add(pid)
    row = find_row_by_id(pid)
    if not row:
        raise ValueError("Missing product")
    if not row[4]:
        return row[3]
    total = sum(composite_cost(c[0], seen)*c[1] for c in composite_components.get(pid,[]))
    return total

# =========================
# Features
# =========================
def feature_view_reports():
    print_inventory()
    ledger.show()

def feature_add_product():
    try:
        name = input("Enter product name: ").strip()
        price = float(input("Enter product price: "))
        stock = int(input("Enter stock quantity: "))
        pid = max(r[0] for r in inventory)+1
        inventory.append([pid,name,stock,price,False])
        ledger.add(f"[{now()}] Added product {name} (ID {pid}), stock={stock}, price={price}")
        print(f"✅ Product '{name}' added successfully!")
        print_inventory()
    except:
        print("❌ Invalid input.")

def feature_update_stock():
    try:
        pid = int(input("Enter Product ID to update: "))
        row = find_row_by_id(pid)
        if not row or row[4]:
            print("❌ Invalid product.")
            return
        delta = int(input("Enter stock change (+/-): "))
        before = row[2]
        row[2] = max(0,row[2]+delta)
        ledger.add(f"[{now()}] Stock update {row[1]} (ID {pid}): {before}->{row[2]}")
        print(f"✅ Stock updated! {row[1]}: {before} -> {row[2]}")
    except:
        print("❌ Invalid input.")

def feature_composite_cost():
    try:
        pid = int(input("Enter Composite Product ID: "))
        row = find_row_by_id(pid)
        if not row or not row[4]:
            print("❌ Not a composite product.")
            return
        print(f"💰 Cost of {row[1]}: ${composite_cost(pid):.2f}")
    except Exception as e:
        print(f"❌ Error: {e}")

def feature_place_order():
    try:
        oid = int(time.time())
        pid = int(input("Enter Product ID to order: "))
        qty = int(input("Enter Quantity: "))
        row = find_row_by_id(pid)
        if not row:
            print("❌ Product not found.")
            return
        if row[2] >= qty:
            order_queue.append((oid,pid,qty))
            ledger.add(f"[{now()}] Order {oid} queued: {row[1]} x{qty}")
            print(f"✅ Order placed for {row[1]} x{qty}")
        else:
            pr = int(input("Backorder priority (1=high): "))
            heapq.heappush(backorder_heap,(pr,oid,pid,qty))
            ledger.add(f"[{now()}] Order {oid} backordered: {row[1]} x{qty}")
            print(f"⚠️ Not enough stock. Backorder created for {row[1]} x{qty}")
    except:
        print("❌ Invalid input.")

def feature_process_and_truck():
    print("1) Process next ORDER\n2) Process next BACKORDER\n3) Show truck\n4) Unload one")
    sub = input("Select: ")
    if sub=="1": process_next_order()
    elif sub=="2": process_next_backorder()
    elif sub=="3": show_truck()
    elif sub=="4": unload_one()

# =========================
# Orders and Truck
# =========================
def process_next_order():
    if not order_queue:
        print("❌ No orders.")
        return
    oid,pid,qty = order_queue.popleft()
    row = find_row_by_id(pid)
    if row and row[2]>=qty:
        row[2]-=qty
        load_truck(pid,row[1],qty)
        ledger.add(f"[{now()}] Order {oid} shipped {row[1]} x{qty}")
        print(f"✅ Order {oid} shipped: {row[1]} x{qty}")
    else:
        heapq.heappush(backorder_heap,(3,oid,pid,qty))

def process_next_backorder():
    if not backorder_heap:
        print("❌ No backorders.")
        return
    pr,oid,pid,qty = heapq.heappop(backorder_heap)
    row = find_row_by_id(pid)
    if row and row[2]>=qty:
        row[2]-=qty
        load_truck(pid,row[1],qty)
        ledger.add(f"[{now()}] Backorder {oid} shipped {row[1]} x{qty}")
        print(f"✅ Backorder {oid} shipped: {row[1]} x{qty}")
    else:
        heapq.heappush(backorder_heap,(pr,oid,pid,qty))

def load_truck(pid,name,qty):
    for _ in range(qty):
        truck_stack.append((pid,name))
    ledger.add(f"[{now()}] Loaded {qty} x {name} onto truck")

def show_truck():
    print("\n--- TRUCK ---")
    if not truck_stack:
        print("(empty)")
    else:
        for pid,name in reversed(truck_stack):
            print(f"{name} (ID {pid})")
    print("------------\n")

def unload_one():
    if not truck_stack:
        print("❌ Truck empty.")
        return
    pid,name = truck_stack.pop()
    ledger.add(f"[{now()}] Unloaded {name} from truck")
    print(f"✅ Unloaded {name}")

# =========================
# Main Menu
# =========================
def main():
    while True:
        print("=== INVENTORY MANAGEMENT ===")
        print("1) View Inventory & Ledger")
        print("2) Add Product")
        print("3) Update Stock")
        print("4) Composite Cost")
        print("5) Place Order")
        print("6) Process Orders/Truck")
        print("0) Exit")
        ch=input("Select: ")
        if ch=="1": feature_view_reports()
        elif ch=="2": feature_add_product()
        elif ch=="3": feature_update_stock()
        elif ch=="4": feature_composite_cost()
        elif ch=="5": feature_place_order()
        elif ch=="6": feature_process_and_truck()
        elif ch=="0": break
        else: print("❌ Invalid choice.")

if __name__=="__main__":
    main()
