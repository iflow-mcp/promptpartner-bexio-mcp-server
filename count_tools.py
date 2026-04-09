#!/usr/bin/env python3
"""
统计工具数量的脚本
"""
import json
import subprocess
import os

def count_tools():
    """统计工具数量"""
    env = os.environ.copy()
    env["BEXIO_API_TOKEN"] = "test_token_for_testing_only"
    
    # 准备请求
    requests = [
        '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"clientInfo":{"name":"test-client","version":"1.0.0"}}}',
        '{"jsonrpc":"2.0","method":"notifications/initialized"}',
        '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
    ]
    
    # 执行命令
    process = subprocess.Popen(
        ["node", "/app/auto-mcp-upload/data/26690/src/dist/index.js"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True
    )
    
    # 发送请求
    for request in requests:
        process.stdin.write(request + "\n")
        process.stdin.flush()
    
    # 读取响应
    output, error = process.communicate(timeout=30)
    
    # 解析工具列表响应
    lines = output.strip().split('\n')
    for line in lines:
        if '"id":2' in line and '"tools"' in line:
            try:
                response = json.loads(line)
                if "result" in response and "tools" in response["result"]:
                    tools = response["result"]["tools"]
                    print(f"✅ 成功获取到 {len(tools)} 个工具")
                    return True
            except json.JSONDecodeError:
                continue
    
    print("❌ 无法统计工具数量")
    return False

if __name__ == "__main__":
    import sys
    success = count_tools()
    sys.exit(0 if success else 1)