import socket
import threading

# Function to receive messages from server
def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if message:
                print(message)
        except:
            break

# Main client function
def start_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('127.0.0.1', 12345))  # Replace with server IP if on different machine

    # Receive initial prompt for name
    print(client_socket.recv(1024).decode('utf-8'))
    name = input()
    client_socket.send(name.encode('utf-8'))

    # Receive acknowledgment from server
    print(client_socket.recv(1024).decode('utf-8'))

    # Start thread to listen for incoming messages
    threading.Thread(target=receive_messages, args=(client_socket,), daemon=True).start()

    # Send messages to other clients in format: target_name:message
    while True:
        message = input()
        client_socket.send(message.encode('utf-8'))

if __name__ == "__main__":
    start_client()