import requests
import sys

BASE_URL = "http://127.0.0.1:5555"

def list_items():
       response = requests.get(f"{BASE_URL}/inventory")
       if response.status_code == 200:
           items = response.json()
           print(f"{'ID':<5} {'Name':<20} {'Barcode':<15} {'Qty':<5} {'Price':<10}")
           for item in items:
               print(f"{item['id']:<5} {item['name']:<20} {item['barcode']:<15} {item['quantity']:<5} {item['price']:<10}")
       else:
           print("Error fetching items.")

def add_item(name, barcode, qty, price):
       data = {"name": name, "barcode": barcode, "quantity": int(qty), "price": float(price)}
       response = requests.post(f"{BASE_URL}/inventory", json=data)
       if response.status_code == 201:
           print(f"Item added: {response.json()}")
       else:
           print(f"Error: {response.text}")

def update_item(item_id, name, qty, price):
       data = {"name": name, "quantity": int(qty), "price": float(price)}
       response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=data)
       if response.status_code == 200:
           print(f"Item updated: {response.json()}")
       else:
           print(f"Error: {response.text}")

def delete_item(item_id):
       response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
       if response.status_code == 200:
           print("Item deleted successfully.")
       else:
           print(f"Error: {response.text}")

def fetch_external(barcode):
       response = requests.get(f"{BASE_URL}/external/product/{barcode}")
       if response.status_code == 200:
           product = response.json()
           print(f"External Product Found: {product}")
           if input("Add to inventory? (y/n): ").lower() == 'y':
               add_item(product['name'], product['barcode'],
                        input("Quantity: "), input("Price: "))
       else:
           print(f"Error: {response.text}")

if __name__ == "__main__":
       if len(sys.argv) < 2:
           print("Usage: list | add | update | delete | fetch")
           sys.exit(1)
       cmd = sys.argv[1]
       if cmd == "list":
           list_items()
       elif cmd == "add" and len(sys.argv) == 6:
           add_item(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
       elif cmd == "update" and len(sys.argv) == 6:
           update_item(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
       elif cmd == "delete" and len(sys.argv) == 3:
           delete_item(sys.argv[2])
       elif cmd == "fetch" and len(sys.argv) == 3:
           fetch_external(sys.argv[2])
       else:
           print("Invalid command or wrong number of arguments.")
