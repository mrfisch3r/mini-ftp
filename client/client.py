import socket

#set host and port
HOST = '127.0.0.1'
PORT = 5106


#function for sending request to server
def send_request(request, clientSocket):

    #send request to server to parse operation
    clientSocket.send(request.encode())

    #determine which operation to perform,
    # and parse filename out of user input
    if request.startswith("get"):
        filename = request.split()[1]
        receive_file(clientSocket, filename)
    elif request.startswith("upload"):
        filename = request.split()[1]
        send_file(clientSocket, filename)

#function to receive file from server (download)
def receive_file(clientSock, filename):

    #open a new file and set it as new<filename> in write/binary mode 
    with open(f"new{filename[0].capitalize()}{filename[1:]}", 'wb') as inputFile:

        #chunk incoming file into 1K bytes and write the output file until
        #end of file
        # TCP is a stream: the EOF marker can be received combined with file bytes
        # or split across recv() calls. Keep a small tail buffer to reliably detect it.
        tail = b""
        marker = b"EOF"
        keep = len(marker) - 1

        while True:
            chunk = clientSock.recv(1024)
            if not chunk:
                # connection closed unexpectedly
                if tail:
                    inputFile.write(tail)
                break

            data = tail + chunk
            idx = data.find(marker)

            if idx != -1:
                # write everything before marker, then stop
                inputFile.write(data[:idx])
                break

            # write all but last (marker_len-1) bytes, keep them as tail
            if len(data) > keep:
                inputFile.write(data[:-keep])
                tail = data[-keep:]
            else:
                tail = data

#function to send to server(upload)
def send_file(clientSocket, filename):
    try:
        
        #open file in read/binary mode 
        with open(filename, 'rb') as sendFile:

            #chunk the file into first 1K bytes
            chunk = sendFile.read(1024)

            #loop through all chunks of the file, until empty
            while chunk:
                clientSocket.send(chunk)
                chunk = sendFile.read(1024)

        #alert server to end of file
        clientSocket.send(b'EOF')

    #if file not found, alert client console
    except FileNotFoundError:
        print(f"File not found.")


#create new socket with socket family of AF_INET address family for IPv4
#and socket type of SOCK_STREAM to be a stream socket (TCP)
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as clientSocket:

    #connect to the server socket by calling accept() in the server socket
    #with the host IP and port number
    clientSocket.connect((HOST, PORT))

    
    while True:

        #get input from user
        request = input("ftp> ")

        #exit option
        if request == 'quit':
            break

        #send request to server socket
        send_request(request, clientSocket)
