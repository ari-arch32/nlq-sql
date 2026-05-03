from backend.main import app


def test_app_startup_routes_are_registered():
    paths = {route.path for route in app.routes}

    assert "/api/documents" in paths
    assert "/api/message" in paths
