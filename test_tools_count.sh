#!/bin/bash

# 设置环境变量
export BEXIO_API_TOKEN="test_token_for_testing_only"

# 创建测试请求文件
cat > /tmp/mcp_test_request.json << 'EOF'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"clientInfo":{"name":"test-client","version":"1.0.0"}}}
EOF

# 发送初始化请求并读取响应
cd /app/auto-mcp-upload/data/26690/src
echo "启动服务器..."
(
    echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"clientInfo":{"name":"test-client","version":"1.0.0"}}}'
    sleep 1
    echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
    sleep 1
    echo '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
) | timeout 10 node dist/index.js 2>&1 | grep -E "(tools|Initialized|Starting|Registered)" | head -20