import json
import pytest
from unittest.mock import patch, mock_open

# Import the module to be tested
import server

CONFIG_FILE = server.CONFIG_FILE


@pytest.fixture
def mock_config_file():
    return CONFIG_FILE


def test_load_proxies_missing_file(mock_config_file):
    with patch("os.path.exists", return_value=False):
        proxies = server.load_proxies()
        assert proxies == []


def test_load_proxies_valid_file(mock_config_file):
    data = {"proxies": [{"name": "test", "url": "http://test.com"}]}
    with (
        patch("os.path.exists", return_value=True),
        patch("builtins.open", mock_open(read_data=json.dumps(data))),
    ):
        proxies = server.load_proxies()
        assert len(proxies) == 1
        assert proxies[0]["name"] == "test"
        assert proxies[0]["url"] == "http://test.com"


def test_load_proxies_corrupt_file(mock_config_file):
    with (
        patch("os.path.exists", return_value=True),
        patch("builtins.open", mock_open(read_data="{invalid_json")),
    ):
        proxies = server.load_proxies()
        assert proxies == []


def test_save_proxy_new():
    with (
        patch("server.load_proxies", return_value=[]),
        patch("builtins.open", mock_open()) as mocked_file,
    ):
        server.save_proxy("new_proxy", "http://new.com")

        mocked_file.assert_called_with(CONFIG_FILE, "w")
        handle = mocked_file()
        # Verify json.dump was called
        # Instead of parsing the written data (which is hard with mock_open),
        # we can verify the call args of write
        args, _ = handle.write.call_args
        # This is a bit brittle, so maybe just check it didn't crash.
        # Better: capture what was written.
        written_content = "".join(call.args[0] for call in handle.write.call_args_list)
        data = json.loads(written_content)
        assert len(data["proxies"]) == 1
        assert data["proxies"][0]["name"] == "new_proxy"


def test_save_proxy_update():
    existing = [{"name": "existing", "url": "http://old.com"}]
    with (
        patch("server.load_proxies", return_value=existing),
        patch("builtins.open", mock_open()) as mocked_file,
    ):
        server.save_proxy("existing", "http://new.com")

        handle = mocked_file()
        written_content = "".join(call.args[0] for call in handle.write.call_args_list)
        data = json.loads(written_content)
        assert len(data["proxies"]) == 1
        assert data["proxies"][0]["url"] == "http://new.com"


@pytest.mark.asyncio
async def test_add_proxy_success():
    with (
        patch("server.save_proxy") as mock_save,
        patch.object(server.mcp, "mount") as mock_mount,
        patch("server.FastMCPProxy") as mock_proxy_cls,
    ):
        # Access the original function via .fn since FunctionTool is not callable
        result = await server.add_proxy.fn("p1", "http://p1.com")

        assert "Added and mounted p1" in result
        mock_save.assert_called_once_with("p1", "http://p1.com")
        mock_mount.assert_called_once()
        # mock_proxy_cls should be instantiated
        mock_proxy_cls.assert_called_once()


def test_list_proxies_empty():
    with patch("server.load_proxies", return_value=[]):
        result = server.list_proxies.fn()
        assert result == "No proxies registered."


def test_list_proxies_with_data():
    proxies = [{"name": "p1", "url": "u1"}, {"name": "p2", "url": "u2"}]
    with patch("server.load_proxies", return_value=proxies):
        result = server.list_proxies.fn()
        assert "p1: u1" in result
        assert "p2: u2" in result
