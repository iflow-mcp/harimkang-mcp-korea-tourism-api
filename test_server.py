import asyncio
import json
import sys

async def test_server():
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-m", "mcp_tourism.server",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env={"KOREA_TOURISM_API_KEY": "test_key"}
    )
    
    # Wait for startup
    await asyncio.sleep(2)
    
    # Initialize
    init_req = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "test", "version": "1.0"}
        }
    }
    proc.stdin.write((json.dumps(init_req) + "\n").encode())
    await proc.stdin.drain()
    
    response = await proc.stdout.readline()
    print(f"Initialize response: {response.decode()}")
    
    # Send initialized notification
    initialized_req = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    proc.stdin.write((json.dumps(initialized_req) + "\n").encode())
    await proc.stdin.drain()
    
    # List tools
    tools_req = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    proc.stdin.write((json.dumps(tools_req) + "\n").encode())
    await proc.stdin.drain()
    
    response = await proc.stdout.readline()
    print(f"Tools response: {response.decode()}")
    
    # Parse tools
    tools_data = json.loads(response.decode())
    if "result" in tools_data and "tools" in tools_data["result"]:
        tools = tools_data["result"]["tools"]
        print(f"\n✅ Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool.get('description', 'No description')[:80]}")
        return len(tools)
    else:
        print(f"❌ Failed to get tools list")
        return 0
    
    proc.terminate()
    await proc.wait()

if __name__ == "__main__":
    count = asyncio.run(test_server())
    sys.exit(0 if count > 0 else 1)
