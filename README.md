# Distributed Chat App

A real-time chat application built with **FastAPI**, **MongoDB Atlas**, **WebSocket**, and **Tkinter**. Supports direct messages (DM), group chats, channel broadcasts, and file sharing.

---

## Prerequisites

- **Python 3.8+**
- **MongoDB Atlas** account (or local MongoDB)
- **pip** package manager

---

## SERVER SETUP (FastAPI Backend)

### 1. Install dependencies

```powershell
pip install -r requirements.txt
```

**Or manually:**
```powershell
pip install fastapi uvicorn motor python-dotenv pymongo bcrypt python-jose passlib
```

### 2. Create server `.env` in project root

Create a file named `.env` in the project root (`e:\sneha\project\chat_app\.env`):

```env
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/
DB_NAME=chat_app_db
JWT_SECRET=your_secret_key
JWT_ALG=HS256
FILE_DIR=storage/uploads
```

** This file is only for server**  
** Required for DB + JWT config**

**Where to get MONGO_URI:**
- Sign up at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
- Create a cluster and database user
- Copy connection string and replace `<username>`, `<password>`, `<cluster>`

### 3. Run the server

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Server will run at:**
- **API**: `http://localhost:8000`
- **WebSocket**: `ws://localhost:8000/ws`
- **Docs**: `http://localhost:8000/docs`

---

## CLIENT SETUP (Tkinter Desktop App)

### 1. Install dependencies

```powershell
pip install requests websocket-client python-dotenv
```

### 2. Create client `.env` inside `client/` folder

Create a file named `.env` inside the `client/` folder (`client/.env`):

```env
# Set this to your server's public IP or domain (no port — the client app appends :8000)
BASE_URL=http://<SERVER_PUBLIC_IP_OR_DOMAIN>
```

Replace <SERVER_PUBLIC_IP_OR_DOMAIN> with your server's public address. Example:
```env
BASE_URL=http://chat.example.com
```

### 3. Run the client

```powershell
python client/main.py
```

**The GUI will open with:**
- Login / Register page
- Chat window (DM, Group, Channel)
- Online users sidebar

---

## First-Time Usage

### Step 1: Register
1. Run the **client** app
2. Click **Register** tab
3. Enter a username and password
4. Click **Register**

### Step 2: Login
1. Enter username and password
2. Click **Login**
3. You will be redirected to the chat window

### Step 3: Chat
- **Direct Messages**: Click a user in the online list, type a message, and click **Send**
- **Groups**: Enter a group name, type a message, and click **Send**
- **Channels**: Enter a channel name, type a message, and click **Broadcast**

---

## Key Files & Their Responsibilities

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app initialization, router registration, startup hook |
| `app/config.py` | Environment variable loader (MongoDB URI, JWT secret, etc.) |
| `app/core/auth.py` | Password hashing (bcrypt) and JWT token creation/decoding |
| `app/core/db.py` | MongoDB Motor client initialization and database accessor |
| `app/core/ws_manager.py` | Manages WebSocket connections, user tracking, broadcasting |
| `app/api/websocket.py` | WebSocket endpoint (authenticate, connect, message routing) |
| `app/api/v1/users.py` | User registration and login endpoints |
| `app/api/v1/files.py` | File upload and download endpoints |
| `app/api/v1/messages.py` | Message history endpoint |
| `app/services/message_service.py` | Handles DM, group, and channel message logic |
| `client/main.py` | Tkinter app bootstrap and WebSocket initialization |
| `client/http_client.py` | HTTP client for register, login, file upload |
| `client/ws_client.py` | WebSocket client (background thread, message dispatch, file download) |
| `client/ui/chat_window.py` | Main chat UI (tabs, message display, send handlers) |
| `client/ui/login_window.py` | Login/Register UI |

---

## Message Flow

### Direct Message (DM)
1. **Client** sends JSON over WebSocket: `{"type": "dm", "from": "alice", "to_username": "bob", "text": "Hi!"}`
2. **Server** receives in `websocket_endpoint`, routes to `handle_dm()`
3. **handle_dm** stores message in MongoDB and sends to Bob via `manager.send_to_user(bob_id, payload)`
4. **Bob's client** receives message and displays in the Direct tab

### File Upload & Notification
1. **Client** uploads file via HTTP POST `/api/v1/files/upload` (form data: file, target_type, target)
2. **Server** saves file to `chat_app/uploads/` and stores metadata in MongoDB
3. **Server** sends WebSocket notification `{"type": "file", "file_id": "...", "filename": "doc.pdf"}` to recipient
4. **Client receives** notification and auto-downloads file via GET `/api/v1/files/download/{file_id}`
5. **File saved** to `client/data/downloads/`

---

## Troubleshooting

### Issue: `MONGO_URI not found` or MongoDB connection fails
**Solution**: 
- Ensure `.env` file exists with correct `MONGO_URI`
- Check MongoDB Atlas network whitelist: add your IP (or 0.0.0.0)
- Verify connection string: `mongodb+srv://user:pass@cluster.mongodb.net/`

### Issue: Client cannot connect to server
**Solution**:
- Ensure server is running: `uvicorn app.main:app --reload`
- Check that client base URL matches server address in `client/http_client.py`
- Firewall may block port 8000 → allow in firewall settings

### Issue: WebSocket connection fails after login
**Solution**:
- Ensure JWT token is valid (check browser console/terminal for decode errors)
- Restart server and client
- Check network connectivity

### Issue: File upload fails
**Solution**:
- Ensure `chat_app/uploads/` directory exists and is writable
- Check disk space
- Verify file size is reasonable (no size limit currently set)

---

## Security Notes

- **JWT tokens expire** after 1 day (configurable in `app/core/auth.py`)
- **Passwords are hashed** using bcrypt
- **WebSocket requires valid JWT token** (passed as query parameter)
- **File paths are sanitized** but consider adding validation for production
- **Database connection uses secure Atlas URI** (connection string in `.env`)


---

## API Endpoints

### Users
- `POST /api/v1/users/register` — Register new user
- `POST /api/v1/users/login` — Login and get JWT token

### Messages
- `GET /api/v1/messages/history/{username}` — Get message history for a user

### Files
- `POST /api/v1/files/upload` — Upload a file (form-data: file, target_type, target)
- `GET /api/v1/files/download/{file_id}` — Download a file

### WebSocket
- `GET /ws?token=<JWT>` — Connect to WebSocket for real-time messaging

---

## Quick Configuration Reference

### Server IP Configuration
**File**: `.env` (in project root)
```env
MONGO_URI=mongodb+srv://user:pass@cluster.mongodb.net/...
DB_NAME=chat_app_db
JWT_SECRET=your_secret_key
JWT_ALG=HS256
FILE_DIR=chat_app/uploads
```

### Client Server Address Configuration
**File**: `client/.env`
```env
BASE_URL=http://<SERVER_PUBLIC_IP_OR_DOMAIN>
```
** Only need to change this one file on client machines to connect to different servers** — set it to the server's IP or domain.

---

