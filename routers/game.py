from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List, Optional
import json
import random

router = APIRouter(prefix="/ws", tags=["game"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# Global Board State for 2048 (4x4)
# 0 represents empty
board = [[0] * 4 for _ in range(4)]

def add_new_tile(b):
    empty_cells = [(r, c) for r in range(4) for c in range(4) if b[r][c] == 0]
    if empty_cells:
        r, c = random.choice(empty_cells)
        # 90% chance of 2, 10% chance of 4
        b[r][c] = 2 if random.random() < 0.9 else 4

def reset_game():
    global board
    board = [[0] * 4 for _ in range(4)]
    add_new_tile(board)
    add_new_tile(board)

# Merge logic
def compress(row):
    """Slide non-zero elements to the left"""
    new_row = [i for i in row if i != 0]
    new_row += [0] * (4 - len(new_row))
    return new_row

def merge(row):
    """Merge adjacent equal elements"""
    for i in range(3):
        if row[i] != 0 and row[i] == row[i+1]:
            row[i] *= 2
            row[i+1] = 0
    return row

def move_left(b):
    new_board = []
    changed = False
    for row in b:
        compressed = compress(row)
        merged = merge(compressed)
        final = compress(merged)
        new_board.append(final)
        if final != row:
            changed = True
    return new_board, changed

def rotate_left(b):
    return [[b[j][3-i] for j in range(4)] for i in range(4)]

def move_logic(direction):
    global board
    changed = False
    temp_board = board

    if direction == 'left':
        temp_board, changed = move_left(temp_board)
    elif direction == 'right':
        # Reverse, move left, reverse
        reversed_board = [row[::-1] for row in temp_board]
        processed, ch = move_left(reversed_board)
        temp_board = [row[::-1] for row in processed]
        changed = ch
    elif direction == 'up':
        # Transpose/Rotate to make up -> left
        rotated = rotate_left(temp_board)
        processed, ch = move_left(rotated)
        # Rotate back (3 times left = 1 right)
        for _ in range(3):
            processed = rotate_left(processed)
        temp_board = processed
        changed = ch
    elif direction == 'down':
         # Rotate so down -> left (3 rotations)
        rotated = temp_board
        for _ in range(3):
            rotated = rotate_left(rotated)
        processed, ch = move_left(rotated)
        # Rotate back (1 time)
        temp_board = rotate_left(processed)
        changed = ch
    
    if changed:
        board = temp_board
        add_new_tile(board)
        return True
    return False

# Initialize
reset_game()

@router.websocket("/game/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    try:
        # Send initial state (flatten for simplicity if needed, but 2D is better for FE logic)
        await websocket.send_text(json.dumps({"type": "state", "board": board}))
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "move":
                direction = message.get("direction")
                if direction in ['left', 'right', 'up', 'down']:
                    updated = move_logic(direction)
                    if updated:
                        await manager.broadcast(json.dumps({"type": "state", "board": board}))
            
            elif message["type"] == "reset":
                reset_game()
                await manager.broadcast(json.dumps({"type": "state", "board": board}))
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"Error: {e}")
        manager.disconnect(websocket)
