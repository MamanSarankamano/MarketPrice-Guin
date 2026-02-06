from app import create_app
import sys

try:
    app = create_app()
    print("Successfully created app.")
except Exception as e:
    print(f"Error creating app: {e}")
    sys.exit(1)

print("\nRegistered Routes:")
for rule in app.url_map.iter_rules():
    print(f"{rule} -> {rule.endpoint}")

print("\nChecking specifically for /api/produits...")
found = False
for rule in app.url_map.iter_rules():
    if '/api/produits' in str(rule):
        found = True
        break

if found:
    print("✅ /api/produits is registered!")
else:
    print("❌ /api/produits is NOT registered.")
