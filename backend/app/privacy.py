from starlette.datastructures import MutableHeaders


class PrivacyHeaders:
    """Apply headers to API responses, including handled failures."""
    def __init__(self,app):
        self.app=app

    async def __call__(self,scope,receive,send):
        if scope['type']!='http':
            return await self.app(scope,receive,send)

        async def send_headers(message):
            if message['type']=='http.response.start':
                headers=MutableHeaders(scope=message)
                headers['X-Content-Type-Options']='nosniff'
                headers['Referrer-Policy']='no-referrer'
                if scope['path'].startswith('/api/'):
                    headers['Cache-Control']='no-store'
            await send(message)
        await self.app(scope,receive,send_headers)
