from fastapi import WebSocket

class WSManager:
    def __init__(self):
        self.users = {}       
        self.groups = {}      
        self.channels = {}    
        self.usernames = {}   

    async def connect(self, user_id: str, ws: WebSocket, username: str):
        """Add a websocket connection for a user and broadcast online users."""
        await ws.accept()
        self.users.setdefault(user_id, []).append(ws)
        self.usernames[user_id] = username
        await self.broadcast_online_users()

    def disconnect(self, user_id: str, ws: WebSocket):
        """Remove a websocket connection for a user and update online users."""
        if user_id in self.users:
            if ws in self.users[user_id]:
                self.users[user_id].remove(ws)
            if not self.users[user_id]:
                # No more connections for this user
                del self.users[user_id]
                self.usernames.pop(user_id, None)

    async def send_to_user(self, user_id: str, data: dict):
        for ws in self.users.get(user_id, []):
            try:
                await ws.send_json(data)
            except Exception:
                pass

    async def broadcast_group(self, group: str, data: dict):
        for uid in self.groups.get(group, set()):
            await self.send_to_user(uid, data)

    async def broadcast_channel(self, channel: str, data: dict):
        for uid in self.channels.get(channel, set()):
            await self.send_to_user(uid, data)

    # Online users
    async def broadcast_online_users(self):
        """Send the current online user list to all connected clients."""
        online_list = list(self.usernames.values())
        for user_ws_list in self.users.values():
            for ws in user_ws_list:
                try:
                    await ws.send_json({"type": "online_users", "users": online_list})
                except Exception:
                    pass

manager = WSManager()
