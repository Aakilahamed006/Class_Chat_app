import socket
import select

HOST = '0.0.0.0'
PORT = 12345

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen()

print(f"Server started on {HOST}:{PORT}")

sockets_list = [server_socket]

# Store socket -> name mapping (simpler and better)
clients = {}

while True:
    read_sockets, _, exception_sockets = select.select(sockets_list, [], sockets_list)

    for notified_socket in read_sockets:

        # New client connection
        if notified_socket == server_socket:
            client_socket, client_address = server_socket.accept()

            client_socket.send("Enter your name: ".encode())
            client_name = client_socket.recv(1024).decode().strip()

            sockets_list.append(client_socket)
            clients[client_socket] = client_name

            client_socket.send(f"Welcome {client_name}! Use target:message".encode())
            print(f"{client_name} connected from {client_address}")

        # Existing client sent message
        else:
            try:
                message = notified_socket.recv(1024).decode()

                if not message:
                    raise Exception()

                sender_name = clients[notified_socket]

                if ":" in message:
                    target_name, msg_body = message.split(":", 1)

                    # Find target socket
                    target_socket = None
                    for sock, name in clients.items():
                        if name == target_name:
                            target_socket = sock
                            break

                    if target_socket:
                        target_socket.send(f"(From {sender_name}) {msg_body}".encode())
                    else:
                        notified_socket.send("User not found.".encode())
                else:
                    notified_socket.send("Use target:message format.".encode())

            except:
                print(f"{clients[notified_socket]} disconnected")

                sockets_list.remove(notified_socket)
                del clients[notified_socket]
                notified_socket.close()

    for notified_socket in exception_sockets:
        sockets_list.remove(notified_socket)
        del clients[notified_socket]
        notified_socket.close()