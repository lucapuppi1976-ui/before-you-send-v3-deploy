"""PublicFiles: a path no file can have (quotes, <, >, :, |, ?, *, control characters) is a plain 404, never a 500
from the file system: on the server, os.stat raised WinError 123 for /%22app.js%22 (Analisi, 5/12/2026)."""
import asyncio

import pytest
from starlette.exceptions import HTTPException

from backend.server import PublicFiles


def get(folder, path):
    scope = {"type": "http", "method": "GET", "path": "/" + path, "headers": [], "query_string": b""}
    return asyncio.run(PublicFiles(directory=str(folder)).get_response(path, scope))


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "app.js").write_text("ok", encoding="utf-8")
    return tmp_path


def test_a_real_file_is_still_served(folder):
    assert get(folder, "app.js").status_code == 200


@pytest.mark.parametrize("path", ['"app.js"', 'app.js"', "<app.js>", "a|b.js", "a*.js", "a?.js", "app.js::$DATA",
                                  "app.js:Zone.Identifier", "app\x00.js", "app\x1f.js"])
def test_a_name_no_file_can_have_is_a_404(folder, path):
    with pytest.raises(HTTPException) as error:
        get(folder, path)
    assert error.value.status_code == 404


def test_a_missing_file_is_still_a_404(folder):
    with pytest.raises(HTTPException) as error:
        get(folder, "nothing.js")
    assert error.value.status_code == 404
