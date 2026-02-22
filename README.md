# Mini FTP-like Client/Server (TCP) — Python

A small “FTP-like” client/server project built with Python TCP sockets. It supports two commands:

- `get <filename>` — download a file from the server
- `upload <filename>` — upload a file to the server

Files are transferred in **1KB chunks**.

> This is a learning project and **not** an implementation of the real FTP standard.

## Repo layout

```
client/
  client.py
  sample_upload.txt
server/
  server.py
  sample_download.txt
```

## Requirements

- Python 3.x
- Works on Windows/macOS/Linux
- Default host/port: `127.0.0.1:5106`

## Run locally (Windows + PowerShell)

Open **two terminals**.

**Terminal 1 (server):**
```powershell
cd .\server
python .\server.py
```

**Terminal 2 (client):**
```powershell
cd .\client
python .\client.py
```

Then at the `ftp>` prompt:

```text
ftp> get sample_download.txt
ftp> upload sample_upload.txt
ftp> quit
```

### What files get created?

This program writes output files using the pattern `new<Filename>` with the **first letter capitalized**.

- After `get sample_download.txt`, the client creates: `client\newSample_download.txt`
- After `upload sample_upload.txt`, the server creates: `server\newSample_upload.txt`

## Verify transfers (optional)

Compare file hashes in PowerShell:

```powershell
# download check
Get-FileHash .\server\sample_download.txt
Get-FileHash .\client\newSample_download.txt

# upload check
Get-FileHash .\client\sample_upload.txt
Get-FileHash .\server\newSample_upload.txt
```

Matching hashes mean the bytes transferred correctly.

## Notes / limitations

- Single-client at a time (no concurrency)
- Host/port are hard-coded
- Uses a simple `EOF` sentinel to mark end-of-file (a more robust protocol would send the file size or use length-prefixed framing)
