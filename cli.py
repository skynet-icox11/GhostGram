from ghostgram.client import request

def ask(prompt):
    return input(prompt).strip()

def main():
    print("\n👻 GhostGram CLI")
    print("1. Register")
    print("2. Log in")
    choice = ask("> ")
    username = ask("Username: ")
    password = input("Password: ")
    if choice == "1":
        result = request({"action": "register", "username": username, "password": password})
        print(result.get("message") if result["ok"] else "Error: " + result["error"])
        if not result["ok"]:
            return
        print("Run CLI again and choose login.")
        return
    result = request({"action": "login", "username": username, "password": password})
    if not result["ok"]:
        print("Login failed:", result["error"])
        return
    user = result["user"]
    print(f"\nWelcome @{user['username']}. Commands: /users, /history USER, /quit")
    print("To message someone, use: @username your message")
    last_id = 0
    while True:
        try:
            incoming = request({"action": "inbox", "user_id": user["id"], "after_id": last_id})
            for msg in incoming.get("messages", []):
                last_id = max(last_id, msg["id"])
                print(f"\n[NEW] @{msg['sender']}: {msg['body']}")
            line = input(f"\n{user['username']}> ").strip()
            if line == "/quit":
                print("Goodbye.")
                break
            if line == "/users":
                people = request({"action": "users"}).get("users", [])
                print(", ".join("@" + p["username"] for p in people if p["id"] != user["id"]))
            elif line.startswith("/history "):
                other = line.split(maxsplit=1)[1]
                history = request({"action": "history", "user_id": user["id"], "other": other})
                if history["ok"]:
                    for m in history["messages"]:
                        print(f"{m['sender']} -> {m['recipient']}: {m['body']}")
                else:
                    print("Error:", history["error"])
            elif line.startswith("@") and " " in line:
                recipient, body = line[1:].split(" ", 1)
                sent = request({"action": "send", "user_id": user["id"],
                                "recipient": recipient, "body": body})
                print(sent.get("message") if sent["ok"] else "Error: " + sent["error"])
            elif line:
                print("Use @username message, /users, /history USER or /quit.")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break
        except OSError as exc:
            print("Backend unavailable. Keep the GUI running first.", exc)
            break

if __name__ == "__main__":
    main()
