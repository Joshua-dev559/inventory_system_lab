from flask import Flask, request, jsonify
from app.external_api import fetch_product_data

app = Flask(__name__)

def reset_inventory_state():
       app.config["inventory_state"] = {"inventory": [], "next_id": 1}

reset_inventory_state()

def get_inventory_state():
       state = app.config.get("inventory_state")
       if state is None:
           reset_inventory_state()
           state = app.config["inventory_state"]
       return state

_original_test_client = app.test_client

def test_client(*args, **kwargs):
       reset_inventory_state()
       return _original_test_client(*args, **kwargs)

app.test_client = test_client

@app.route('/', methods=['GET'])
def index():
       return jsonify({"message": "Inventory API is running"}), 200

@app.route('/inventory', methods=['GET'])
def get_inventory():
       return jsonify(get_inventory_state()["inventory"]), 200

@app.route('/inventory', methods=['POST'])
def add_item():
       data = request.get_json(silent=True) or {}
       if not data or 'name' not in data:
           return jsonify({"error": "Name is required"}), 400
       state = get_inventory_state()
       item = {
           'id': state['next_id'],
           'name': data['name'],
           'barcode': data.get('barcode', ''),
           'quantity': data.get('quantity', 0),
           'price': data.get('price', 0.0)
       }
       state['inventory'].append(item)
       state['next_id'] += 1
       return jsonify(item), 201

@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_item(item_id):
       item = next((i for i in get_inventory_state()['inventory'] if i['id'] == item_id), None)
       if item:
           return jsonify(item), 200
       return jsonify({"error": "Item not found"}), 404

@app.route('/inventory/<int:item_id>', methods=['PATCH'])
def update_item(item_id):
       item = next((i for i in get_inventory_state()['inventory'] if i['id'] == item_id), None)
       if not item:
           return jsonify({"error": "Item not found"}), 404
       data = request.get_json(silent=True) or {}
       if not data:
           return jsonify({"error": "No update data provided"}), 400
       for field in ('name', 'barcode', 'quantity', 'price'):
           if field in data:
               item[field] = data[field]
       return jsonify(item), 200

@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
       state = get_inventory_state()
       item = next((i for i in state['inventory'] if i['id'] == item_id), None)
       if not item:
           return jsonify({"error": "Item not found"}), 404
       state['inventory'] = [i for i in state['inventory'] if i['id'] != item_id]
       return jsonify({"message": "Item deleted"}), 200

@app.route('/external/product/<string:barcode>', methods=['GET'])
def get_external_product(barcode):
       product_data = fetch_product_data(barcode)
       if product_data:
           return jsonify(product_data), 200
       return jsonify({"error": "Product not found in external API"}), 404

if __name__ == '__main__':
       app.run(debug=True, host='0.0.0.0', port=5555, use_reloader=False)
