import socket
import threading
import sys
import json

HOST = '127.0.0.1'
PORT = 12345

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

# Receive "Enter your name"
print(client_socket.recv(1024).decode())

name = input("Your Name: ").strip()
client_socket.send(name.encode())

# Receive welcome JSON
welcome_data = json.loads(client_socket.recv(1024).decode())
print(f"{welcome_data['text']}")
print("Format: receiver_name:message")

def receive_messages():
    while True:
        try:
            message = client_socket.recv(1024)
            if not message:
                print("Disconnected from server")
                sys.exit()
            data = json.loads(message.decode())
            print(f"\nFrom {data['sender']}: {data['text']}\n> ", end="")
        except Exception as e:
            print("Error receiving message:", e)
            sys.exit()

# Start thread for receiving messages
threading.Thread(target=receive_messages, daemon=True).start()

# Main thread handles sending messages
while True:
    user_input = input("> ").strip()
    if ':' in user_input:
        receiver, text = user_input.split(':', 1)
        message_data = {
            "status": "1",
            "sender": name,
            "receiver": receiver.strip(),
            "text": text.strip()
        }
        client_socket.send(json.dumps(message_data).encode())
    else:
        print("Use format receiver_name:message")