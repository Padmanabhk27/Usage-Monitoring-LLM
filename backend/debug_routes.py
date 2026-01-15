from backend.main import app

for route in app.routes:
    # Handle different route types
    if hasattr(route, "methods"):
        print(f"Path: {route.path} | Methods: {route.methods}")
    else:
        print(f"Path: {route.path}")
