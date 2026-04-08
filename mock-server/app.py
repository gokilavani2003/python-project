from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Load customer data
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def get_customers():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/api/customers', methods=['GET'])
def list_customers():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        if page < 1 or limit < 1:
            return jsonify({"error": "Page and limit must be >= 1"}), 400
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    customers = get_customers()
    total = len(customers)

    # Calculate pagination indices
    start = (page - 1) * limit
    end = start + limit
    
    data = customers[start:end]

    return jsonify({
        "data": data,
        "total": total,
        "page": page,
        "limit": limit
    })

@app.route('/api/customers/<string:customer_id>', methods=['GET'])
def get_customer(customer_id):
    customers = get_customers()
    for cust in customers:
        if str(cust.get('customer_id')) == customer_id:
            return jsonify(cust)
    return jsonify({"error": f"Customer {customer_id} not found"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
