# This code is to test sending normal messages to the raspberry Pi 4 B

import socket

HOST = '192.168.0.3' # IP of raspi 4 david_nguyen
PORT = 5000          # Generally any port in the thousands should be fine

# ------------------------- connecting the client to the server -----------------------------------------
# output: communication access to the server (main TCP connection)  
def connect_to_server(): 
    tcp_connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_connection.connect((HOST, PORT))

    print("Connected to", HOST)
    return tcp_connection 


# ------------------------- data handling before transmitting to the server -----------------------------
# input: the main TCP connection (connection to the server)
def data_transfer_to_server(tcp_connection):

    # TO BE REPLACED WITH AUDIOMOTH DATA BYTE PACKETS
    message = input("Enter message: ")
    tcp_connection.sendall(message.encode())     # convert message to bytes, then send 


# Connect to host 
tcp_conn = connect_to_server()

# Wait for user input and transmit messages 
while True:
    # send data from the client to server
    data_transfer_to_server(tcp_conn)

    # Termination sequence 
    reply = tcp_conn.recv(1024).decode()
    print("Server response: ", reply)
    if reply == "TERMINATE": 
        break
