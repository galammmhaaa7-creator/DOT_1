from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.socket import manager
from app.api import deps
from jose import jwt, JWTError
from app.core.config import settings

router = APIRouter()

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    # Authenticate via query param token or just assume client_id is passed for now
    # Ideally send token in header or query param: ws://.../ws?token=...
    # client_id here acts as the 'sub' we use in ConnectionManager (user:1, driver:5)
    
    # We should validate token here. 
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        # Validate that client_id matches token sub?
        # if user_id != client_id: ...
        
        # For simplicity, we use the token's sub as the identifier
        await manager.connect(websocket, user_id)
        
        try:
            while True:
                data = await websocket.receive_text()
                # Handle incoming messages (e.g., location update)
                # await manager.send_personal_message(f"You wrote: {data}", user_id)
                pass
        except WebSocketDisconnect:
            manager.disconnect(websocket, user_id)
            
    except JWTError:
        await websocket.close(code=1008)
