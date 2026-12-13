import pytest

from client_app.app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test-client-secret",
        "SESSION_TYPE": "filesystem",
        "SESSION_FILE_DIR": str(tmp_path),
        "WTF_CSRF_ENABLED": False,
        "API_BASE_URL": "http://127.0.0.1:5000",
    })


@pytest.fixture
def client(app):
    return app.test_client()
