"""`penny board --allow-host`: the extra names reach the server's Host check."""

from penny import __main__, board


def test_allow_host_reaches_the_handler(monkeypatch, tmp_path):
    seen = {}

    class Server:
        def __init__(self, address, handler):
            seen["address"] = address

        def serve_forever(self):
            pass

        def server_close(self):
            pass

    def handler(cfg, names=()):
        seen["names"] = set(names)

    monkeypatch.setattr(board, "ThreadingHTTPServer", Server)
    monkeypatch.setattr(board, "make_handler", handler)
    board.serve(tmp_path, host="0.0.0.0", allow_hosts=("board.example", "board"))
    assert seen == {"address": ("0.0.0.0", 8766), "names": {"board.example", "board"}}


def test_allow_host_is_repeatable_on_the_command_line(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(board, "serve", lambda root, **kw: seen.update(kw))
    monkeypatch.setattr("sys.argv", ["penny", "--home", str(tmp_path), "board", "--allow-host", "a.example", "--allow-host", "b"])
    __main__.main()
    assert seen["allow_hosts"] == ("a.example", "b")


def test_an_unlisted_name_is_still_refused():
    assert board.host_allowed("board.example", "0.0.0.0", 8766, frozenset({"board.example"}))
    assert not board.host_allowed("evil.example", "0.0.0.0", 8766, frozenset({"board.example"}))
