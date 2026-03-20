class RedisManager:
    def __init__(self):
        self.connected = False
        # self.redis = aioredis.from_url("redis://localhost:6379") # real redis logic when enabled
        pass
        
    async def connect(self):
        self.connected = True
        
    async def disconnect(self):
        self.connected = False

redis_manager = RedisManager()
