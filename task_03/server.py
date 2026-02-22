import socket
import select
import json

HOST = '0.0.0.0'
PORT = 12345

# Create server socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen()

print(f"ClassChat Server started on {HOST}:{PORT}")

# List of sockets for select()
sockets_list = [server_socket]

# Dictionary: username -> socket
clients = {}

def get_username(client_socket):
    for username, sock in clients.items():
        if sock == client_socket:
            return username
    return None

while True:
    read_sockets, _, exception_sockets = select.select(sockets_list, [], sockets_list)

    for notified_socket in read_sockets:

        # New connection
        if notified_socket == server_socket:
            client_socket, client_address = server_socket.accept()
            client_socket.send("Enter your name: ".encode())

            username = client_socket.recv(1024).decode().strip()

            if username in clients:
                client_socket.send("Username already taken. Disconnecting.".encode())
                client_socket.close()
                continue

            sockets_list.append(client_socket)
            clients[username] = client_socket

            print(f"{username} connected from {client_address}")

            welcome_msg = {
                "status": "1",
                "sender": "Server",
                "receiver": username,
                "text": f"Welcome {username}! You can send messages using receiver_name:message"
            }

            client_socket.send(json.dumps(welcome_msg).encode())

        # Existing client message
        else:
            try:
                message = notified_socket.recv(1024)

                if not message:
                    # Client disconnected
                    username = get_username(notified_socket)
                    if username:
                        print(f"{username} disconnected")
                        del clients[username]
                    sockets_list.remove(notified_socket)
                    notified_socket.close()
                    continue

                data = json.loads(message.decode())

                sender = data["sender"]
                receiver = data["receiver"]
                text = data["text"]

                print(f"Message from {sender} to {receiver}: {text}")

                if receiver in clients:
                    clients[receiver].send(json.dumps(data).encode())
                else:
                    error_msg = {
                        "status": "0",
                        "sender": "Server",
                        "receiver": sender,
                        "text": f"User '{receiver}' not found."
                    }
                    clients[sender].send(json.dumps(error_msg).encode())

            except Exception as e:
                username = get_username(notified_socket)
                if username:
                    print(f"{username} error/disconnected")
                    del clients[username]
                sockets_list.remove(notified_socket)
                notified_socket.close()

    for notified_socket in exception_sockets:
        sockets_list.remove(notified_socket)
        notified_socket.close()