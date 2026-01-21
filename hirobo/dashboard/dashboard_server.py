import asyncio
import json
import logging
import os
from aiohttp import web
from typing import Set

logger = logging.getLogger(__name__)

class DashboardServer:
    def __init__(self, host='0.0.0.0', port=8081):
        self.host = host
        self.port = port
        self.app = web.Application()
        self.runner = None
        self.site = None
        self.websockets: Set[web.WebSocketResponse] = set()
        
        # Setup routes
        self.app.router.add_get('/', self.handle_index)
        self.app.router.add_get('/ws', self.handle_websocket)
        
        # Serve static files
        static_path = os.path.join(os.path.dirname(__file__), 'static')
        self.app.router.add_static('/static', static_path)

    async def start(self):
        self.runner = web.AppRunner(self.app)
        await self.runner.setup()
        self.site = web.TCPSite(self.runner, self.host, self.port)
        await self.site.start()
        logger.info(f"Dashboard running at http://localhost:{self.port}")

    async def stop(self):
        if self.site:
            await self.site.stop()
        if self.runner:
            await self.runner.cleanup()

    async def handle_index(self, request):
        return web.FileResponse(os.path.join(os.path.dirname(__file__), 'static', 'index.html'))

    async def handle_websocket(self, request):
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        
        self.websockets.add(ws)
        try:
            async for msg in ws:
                if msg.type == web.WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    if data.get('type') == 'button':
                        # Update button state in a shared dictionary
                        # In a real app, we'd need a cleaner way to expose this to the robot
                        if hasattr(self, 'button_states'):
                            self.button_states[data['id']] = data['pressed']
                    elif data.get('type') == 'target':
                        if hasattr(self, 'target_callback'):
                            self.target_callback(data['value'])
        finally:
            self.websockets.discard(ws)
        return ws

    async def broadcast(self, data: dict):
        if not self.websockets:
            return
        
        message = json.dumps(data)
        # Create a list of tasks to send messages to all connected clients
        tasks = [ws.send_str(message) for ws in self.websockets]
        # Run all send tasks concurrently
        await asyncio.gather(*tasks, return_exceptions=True)
