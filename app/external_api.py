import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_product_data(barcode):
       url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
       try:
           response = requests.get(url, timeout=10, headers=HEADERS)
           if response.status_code == 200:
               data = response.json()
               if data.get('status') == 1:
                   product = data.get('product', {})
                   return {
                       'name': product.get('product_name', 'Unknown Product'),
                       'barcode': barcode,
                       'brand': product.get('brands', 'Unknown Brand'),
                       'category': product.get('categories', 'Unknown Category')
                   }
           return None
       except requests.exceptions.RequestException as e:
           print(f"Error fetching data from OpenFoodFacts: {e}")
           return None
