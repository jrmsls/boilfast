"""Cover pydantic.ValidationError handler from core.errors.add_error_handlers."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ValidationError

from boilfast.core.errors import add_error_handlers


class Mini(BaseModel):
    n: int


def _app():
    app = FastAPI()
    add_error_handlers(app)

    @app.get("/boom-validation")
    def boom_validation():
        # Raise a pydantic.ValidationError explicitly to hit our handler (422)
        try:
            # This will fail because 'n' expects an int
            Mini.model_validate({"n": "not-an-int"})
        except ValidationError as exc:
            raise exc

    return app


def test_pydantic_validation_error_handler_returns_json_422():
    c = TestClient(_app())
    r = c.get("/boom-validation")
    assert r.status_code == 422
    body = r.json()
    # Our handler returns {"error": {"code": "...", "message": "...", "details": {...}}}
    assert isinstance(body, dict)
    assert "error" in body and "code" in body["error"]
    assert body["error"]["code"] == "UNPROCESSABLE_ENTITY"
    assert "details" in body["error"]
