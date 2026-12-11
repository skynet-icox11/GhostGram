import json
import socketserver
from .config import HOST, PORT
from .storage import init_db
from . import service
from .service import AppError

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            raw = self.rfile.readline(1024 * 1024)
            if not raw:
                return
            request = json.loads(raw.decode("utf-8"))
            action = request.get("action")
            if action == "register":
                result = service.register(request.get("username"), request.get("password"))
            elif action == "login":
                result = service.login(request.get("username"), request.get("password"))
            elif action == "users":
                result = {"ok": True, "users": service.users()}
            elif action == "send":
                result = service.send_message(
                    int(request.get("user_id", 0)),
                    request.get("recipient", ""),
                    request.get("body", "")
                )
            elif action == "inbox":
                result = {"ok": True, "messages": service.inbox(
                    int(request.get("user_id", 0)),
                    int(request.get("after_id", 0))
                )}
            elif action == "history":
                result = {"ok": True, "messages": service.history(
                    int(request.get("user_id", 0)),
                    request.get("other", "")
                )}
            else:
                raise AppError("Unknown action.")
        except (AppError, ValueError, json.JSONDecodeError) as exc:
            result = {"ok": False, "error": str(exc)}
        except Exception:
            result = {"ok": False, "error": "Internal server error."}
        self.wfile.write((json.dumps(result) + "\n").encode("utf-8"))

class LocalServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def run_server():
    init_db()
    with LocalServer((HOST, PORT), Handler) as server:
        print(f"GhostGram backend listening on {HOST}:{PORT}")
        server.serve_forever()

if __name__ == "__main__":
    run_server()
