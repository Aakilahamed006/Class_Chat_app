import socket
import threading

HOST = '127.0.0.1'
PORT = 12345

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

print(client_socket.recv(1024).decode())  # Enter your name
name = input("Your Name: ")
client_socket.send(name.encode())

print(client_socket.recv(1024).decode())  # Welcome message


# Thread to receive messages
def receive():
    while True:
        try:
            message = client_socket.recv(1024).decode()
            if not message:
                print("Disconnected from server")
                break
            print(f"\n{message}\n> ", end="")
        except:
            break


receive_thread = threading.Thread(target=receive)
receive_thread.daemon = True
receive_thread.start()


# Main thread handles sending
while True:
    message = input("> ")
    if message:
        client_socket.send(message.encode())