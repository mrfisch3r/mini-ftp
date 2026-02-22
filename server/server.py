import socket

#set host and port
HOST = '127.0.0.1'
PORT = 5106




#function to connect to client and determine ftp operation requested by user
def connect_client(connection):
    while True:
        
        #receive the client request as binary data, and convert into a string
        request = connection.recv(1024).decode()
        if not request:
            break

        #split request to a list and get operation and filename,
        #separated by whitespace
        requestParts = request.split()

        #check that there are two parts
        if len(requestParts) < 2:
            connection.send("Invalid input. \nPlease enter <operation> <filename>\n".encode())
            continue

        #set variable names for input parts
        operation = requestParts[0]
        filename = requestParts[1]

        #send or recieve file based on user input
        if operation == 'get':
            send_file(connection, filename)
        elif operation == 'upload':
            receive_file(connection, filename)
        else:
            connection.send("Incorrect operation.\nPlease enter either 'get' or 'upload' as first argument.\n".encode())


#function to send file to client (download)
def send_file(connection, filename):
    try:
        
        #open file in read/binary mode
        with open(filename, 'rb') as sendFile:

            #chunk the file into first 1K bytes
            chunk = sendFile.read(1024)

            #loop through all chunks of the file, until empty
            while chunk:
                connection.send(chunk)
                chunk = sendFile.read(1024)
                
        #alert client to end of file
        connection.send(b'EOF')
        
    #if file not found, alert client    
    except FileNotFoundError:
        # Send an error message and still terminate the stream to avoid client hanging
        connection.send("File not found\n".encode())
        connection.send(b'EOF')

#function to recieve file from client (upload)
def receive_file(connection, filename):

    #open a new file and set it as new<filename> in write/binary mode
    with open(f"new{filename[0].capitalize()}{filename[1:]}", 'wb') as outputFile:
    
        #chunk incoming file into 1K bytes and write to output file until
        #end of file
        # TCP is a stream: the EOF marker can be received combined with file bytes
        # or split across recv() calls. Keep a small tail buffer to reliably detect it.
        tail = b""
        marker = b"EOF"
        keep = len(marker) - 1

        while True:
            chunk = connection.recv(1024)
            if not chunk:
                # connection closed unexpectedly
                if tail:
                    outputFile.write(tail)
                break

            data = tail + chunk
            idx = data.find(marker)

            if idx != -1:
                # write everything before marker, then stop
                outputFile.write(data[:idx])
                break

            # write all but last (marker_len-1) bytes, keep them as tail
            if len(data) > keep:
                outputFile.write(data[:-keep])
                tail = data[-keep:]
            else:
                tail = data


#create new socket with socket family of AF_INET address family for IPv4
#and socket type of SOCK_STREAM to be a stream socket (TCP)
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as serverSocket:

    #assign the IP address and port number to make socket a server socket
    serverSocket.bind((HOST, PORT))

    #make socket ready for accepting connections and display the
    #host IP and port number
    serverSocket.listen()
    print(f"HOST: {HOST}\nPORT: {PORT}")

        
    while True:

        #when a client connects, create a new socket object and store
        #address to print to server console
        connection, address = serverSocket.accept()
            
        print(f"{address} connected.")

        #call connection function
        connect_client(connection)
        connection.close()
