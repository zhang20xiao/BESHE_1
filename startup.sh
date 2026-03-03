#!/bin/bash

# ========================================
# 机车检修数字孪生系统 - 完整启动脚本
# ========================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  🚂 机车检修数字孪生系统 - 完整启动${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}\n"

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ========================================
# 检查依赖工具
# ========================================
echo -e "${YELLOW}[1/5] 检查依赖工具...${NC}"

# 检查 Docker
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓ Docker 已安装${NC}"
else
    echo -e "${RED}✗ Docker 未安装，请先安装 Docker${NC}"
    exit 1
fi

# 检查 Python
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✓ Python 3 已安装${NC}"
else
    echo -e "${RED}✗ Python 3 未安装${NC}"
    exit 1
fi

# 检查 Java
if command -v java &> /dev/null; then
    echo -e "${GREEN}✓ Java 已安装${NC}"
else
    echo -e "${RED}✗ Java 未安装，请先安装 Java 11+${NC}"
    exit 1
fi

# 检查 Node.js
if command -v node &> /dev/null; then
    echo -e "${GREEN}✓ Node.js 已安装${NC}"
else
    echo -e "${RED}✗ Node.js 未安装${NC}"
    exit 1
fi

# ========================================
# 启动 MQTT Broker
# ========================================
echo -e "\n${YELLOW}[2/5] 启动 MQTT Broker...${NC}"

if docker ps -a --format '{{.Names}}' | grep -q '^mosquitto$'; then
    docker rm -f mosquitto 2>/dev/null || true
fi

docker run -d \
    --name mosquitto \
    -p 1883:1883 \
    -p 9001:9001 \
    eclipse-mosquitto:latest

sleep 3

if docker ps --format '{{.Names}}' | grep -q '^mosquitto$'; then
    echo -e "${GREEN}✓ MQTT Broker 启动成功${NC}"
    echo -e "  地址: localhost:1883"
else
    echo -e "${RED}✗ MQTT Broker 启动失败${NC}"
    exit 1
fi

# ========================================
# 启动边缘代理 (Python)
# ========================================
echo -e "\n${YELLOW}[3/5] 启动边缘代理 (Python)...${NC}"

EDGE_AGENT_DIR="$SCRIPT_DIR/edge-agent"

if [ ! -d "$EDGE_AGENT_DIR" ]; then
    echo -e "${RED}✗ 边缘代理目录不存在: $EDGE_AGENT_DIR${NC}"
    exit 1
fi

cd "$EDGE_AGENT_DIR"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
if [ -f "requirements.txt" ]; then
    echo "安装 Python 依赖..."
    pip install -r requirements.txt -q
fi

# 后台启动边缘代理
echo "启动边缘代理..."
nohup python3 edge_agent_complete.py > edge_agent.log 2>&1 &
EDGE_AGENT_PID=$!

echo -e "${GREEN}✓ 边缘代理已启动 (PID: $EDGE_AGENT_PID)${NC}"
echo -e "  日志文件: $EDGE_AGENT_DIR/edge_agent.log"

# ========================================
# 启动云端数据服务 (Java Spring Boot)
# ========================================
echo -e "\n${YELLOW}[4/5] 启动云端数据服务 (Java)...${NC}"

CLOUD_SERVICE_DIR="$SCRIPT_DIR/cloud-services/data-service"

if [ ! -d "$CLOUD_SERVICE_DIR" ]; then
    echo -e "${RED}✗ 云端服务目录不存在: $CLOUD_SERVICE_DIR${NC}"
    exit 1
fi

cd "$CLOUD_SERVICE_DIR"

# 构建并启动 Spring Boot 应用
if [ -f "pom.xml" ]; then
    echo "编译 Spring Boot 应用..."
    mvn clean spring-boot:run -DskipTests -q &
    SPRING_PID=$!

    echo -e "${GREEN}✓ 数据服务已启动 (PID: $SPRING_PID)${NC}"
    echo -e "  日志地址: http://localhost:8080/api/health"

    # 等待 Spring Boot 启动
    sleep 10
else
    echo -e "${RED}✗ pom.xml 文件不存在${NC}"
fi

# ========================================
# 启动前端应用 (Vue 3)
# ========================================
echo -e "\n${YELLOW}[5/5] 启动前端应用 (Vue 3)...${NC}"

FRONTEND_DIR="$SCRIPT_DIR/frontend"

if [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}✗ 前端目录不存在: $FRONTEND_DIR${NC}"
    exit 1
fi

cd "$FRONTEND_DIR"

# 安装依赖
if [ -f "package.json" ]; then
    echo "安装 Node.js 依赖..."
    npm install -q
fi

# 后台启动 Vite 开发服务器
echo "启动 Vite 开发服务器..."
npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!

echo -e "${GREEN}✓ 前端应用已启动 (PID: $FRONTEND_PID)${NC}"
echo -e "  访问地址: http://localhost:3000"
echo -e "  日志文件: $FRONTEND_DIR/frontend.log"

# ========================================
# 启动成功提示
# ========================================
echo -e "\n${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  ✓ 系统启动完成！${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}\n"

echo -e "${GREEN}系统服务状态：${NC}"
echo -e "  🔧 MQTT Broker:  ${GREEN}http://localhost:1883${NC}"
echo -e "  📡  数据服务:     ${GREEN}http://localhost:8080${NC}"
echo -e "  🌐 前端应用:     ${GREEN}http://localhost:3000${NC}"

echo -e "\n${YELLOW}关键进程 PID：${NC}"
echo -e "  MQTT Broker:     mosquitto (Docker)"
echo -e "  边缘代理:        $EDGE_AGENT_PID"
echo -e "  数据服务:        $SPRING_PID"
echo -e "  前端应用:        $FRONTEND_PID"

echo -e "\n${YELLOW}查看日志：${NC}"
echo -e "  tail -f $EDGE_AGENT_DIR/edge_agent.log"
echo -e "  tail -f $FRONTEND_DIR/frontend.log"

echo -e "\n${YELLOW}数据流向：${NC}"
echo -e "  边缘设备 → MQTT → 云端服务 → WebSocket → 前端"

echo -e "\n${YELLOW}停止系统：${NC}"
echo -e "  kill $EDGE_AGENT_PID $SPRING_PID $FRONTEND_PID"
echo -e "  docker stop mosquitto"

echo -e "\n${BLUE}按 Ctrl+C 停止前端开发服务器${NC}\n"
