#!/usr/bin/env python3
"""
替代的MCP服务器测试脚本
使用更大的缓冲区来处理大量工具
"""
import asyncio
import json
import os
import subprocess
import sys

# 增加默认缓冲区大小
asyncio.StreamReader._limit = 1024 * 1024  # 1MB

async def read_large_response(reader):
    """读取可能很大的响应"""
    chunks = []
    while True:
        try:
            chunk = await reader.read(8192)
            if not chunk:
                break
            chunks.append(chunk)
        except Exception as e:
            print(f"读取数据时发生错误: {e}")
            break
    
    data = b''.join(chunks)
    return data.decode()

async def test_mcp_server():
    """测试MCP服务器"""
    print("启动MCP服务器...")
    
    # 设置环境变量
    env = os.environ.copy()
    env["BEXIO_API_TOKEN"] = "test_token_for_testing_only"
    
    # 启动服务器
    process = await asyncio.create_subprocess_exec(
        "node", "/app/auto-mcp-upload/data/26690/src/dist/index.js",
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env
    )
    
    # 等待服务器启动
    await asyncio.sleep(2)
    
    if process.returncode is not None:
        print(f"服务器启动失败，退出码: {process.returncode}")
        stderr_output = await process.stderr.read()
        print(f"错误输出: {stderr_output.decode()}")
        return False
    
    print("服务器启动成功")
    
    try:
        # 发送初始化请求
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "clientInfo": {"name": "test-client", "version": "1.0.0"}
            }
        }
        
        request_json = json.dumps(init_request) + "\n"
        process.stdin.write(request_json.encode())
        await process.stdin.drain()
        
        # 读取初始化响应
        response_data = await read_large_response(process.stdout)
        if not response_data:
            print("未收到初始化响应")
            return False
        
        # 查找JSON响应
        lines = response_data.strip().split('\n')
        init_response = None
        for line in lines:
            if line.strip().startswith('{'):
                try:
                    init_response = json.loads(line.strip())
                    break
                except json.JSONDecodeError:
                    continue
        
        if not init_response:
            print("无法解析初始化响应")
            return False
            
        if "error" in init_response:
            print(f"初始化失败: {init_response['error']}")
            return False
        
        print("初始化成功")
        
        # 发送通知
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        notification_json = json.dumps(initialized_notification) + "\n"
        process.stdin.write(notification_json.encode())
        await process.stdin.drain()
        
        # 发送list_tools请求
        list_tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        list_tools_json = json.dumps(list_tools_request) + "\n"
        process.stdin.write(list_tools_json.encode())
        await process.stdin.drain()
        
        # 读取工具列表响应
        print("等待工具列表响应...")
        
        # 使用更长的超时时间
        try:
            response_data = await asyncio.wait_for(
                read_large_response(process.stdout), 
                timeout=60
            )
        except asyncio.TimeoutError:
            print("读取响应超时")
            return False
        
        if not response_data:
            print("未收到工具列表响应")
            return False
        
        # 查找JSON响应
        lines = response_data.strip().split('\n')
        tools_response = None
        for line in lines:
            if line.strip().startswith('{'):
                try:
                    tools_response = json.loads(line.strip())
                    break
                except json.JSONDecodeError:
                    continue
        
        if not tools_response:
            print("无法解析工具列表响应")
            return False
            
        if "error" in tools_response:
            print(f"获取工具列表失败: {tools_response['error']}")
            return False
        
        if "result" in tools_response and "tools" in tools_response["result"]:
            tools = tools_response["result"]["tools"]
            print(f"✅ 成功获取到 {len(tools)} 个工具")
            
            # 显示前5个和后5个工具
            print("\n前5个工具:")
            for i, tool in enumerate(tools[:5], 1):
                print(f"   {i}. {tool.get('name', '未知')}")
            
            if len(tools) > 10:
                print(f"   ... (跳过 {len(tools) - 10} 个工具)")
                print("\n后5个工具:")
                for i, tool in enumerate(tools[-5:], len(tools) - 4):
                    print(f"   {i}. {tool.get('name', '未知')}")
            
            return True
        else:
            print("响应格式不正确")
            return False
            
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 清理进程
        if process:
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    if success:
        print("\n🎉 测试通过！")
        sys.exit(0)
    else:
        print("\n❌ 测试失败！")
        sys.exit(1)