import socket
import threading

# Dictionary to store connected clients: {client_name: client_socket}
clients = {}

# Handle communication between clients
def handle_client(client_socket, client_name):
    while True:
        try:
            # Receive message from client
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break

            # Expected format: target_name:message
            if ":" in data:
                target_name, message = data.split(":", 1)
                if target_name in clients:
                    # Prepend (From sender) to forwarded message
                    clients[target_name].send(f"(From {client_name}) {message}".encode('utf-8'))
                else:
                    client_socket.send(f"Server: Client '{target_name}' not connected.".encode('utf-8'))
            else:
                client_socket.send("Server: Incorrect format. Use target_name:message".encode('utf-8'))
        except:
            break

    # Remove client if disconnected
    client_socket.close()
    del clients[client_name]
    print(f"{client_name} disconnected.")

# Main server function
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('0.0.0.0', 12345))
    server.listen(5)
    print("Server started. Waiting for clients...")

    while True:
        client_socket, addr = server.accept()
        client_socket.send("Enter your name: ".encode('utf-8'))
        client_name = client_socket.recv(1024).decode('utf-8')
        clients[client_name] = client_socket
        print(f"{client_name} connected from {addr}")

        # Send acknowledgment
        client_socket.send(f"Welcome {client_name}! You can chat using target_name:message".encode('utf-8'))

        # Start thread for this client
        threading.Thread(target=handle_client, args=(client_socket, client_name), daemon=True).start()

if __name__ == "__main__":
    start_server()