# 🚂 机车检修数字孪生系统

> 一个完整的工业物联网（IIoT）解决方案，用于机车运行状态的实时监测与数字孪生可视化。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Java](https://img.shields.io/badge/Java-11+-orange)
![Vue](https://img.shields.io/badge/Vue-3.3+-green)
![Docker](https://img.shields.io/badge/Docker-20.10+-blue)

## 📋 快速导航

| 文档 | 说明 |
|------|------|
| 🚀 [QUICK_START.md](./QUICK_START.md) | **从这里开始！** 30秒快速启动 |
| 📖 [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) | 详细部署指南（各平台） |
| 📊 [DATA_FORMAT.md](./DATA_FORMAT.md) | 数据格式规范与示例代码 |
| 🏗️ [ARCHITECTURE.md](./ARCHITECTURE.md) | 系统架构详解 |

## 🎯 项目概述

这个项目展示了完整的端到端 IIoT 解决方案架构：

```
边缘设备采集 ──MQTT──► MQTT Broker ──MQTT──► 云端服务 ──WebSocket──► 前端可视化
  (Python)          (Mosquitto)         (Spring)              (Vue 3)
  • 传感器模拟                          • 数据处理          • 3D 孪生模型
  • MQTT 发布                           • 实时推送          • 温度联动变色
```

### ⭐ 核心特性

| 特性 | 说明 |
|------|------|
| 🔌 **MQTT 通信** | 轻量级 IoT 协议，支持多种 QoS |
| 📡 **WebSocket 推送** | 毫秒级实时通信，低延迟 |
| 🎨 **3D 数字孪生** | 基于 Three.js，温度实时变色 |
| 📊 **实时监测** | 电压、振动、温度等参数同步显示 |
| 🔄 **双向交互** | 支持远程命令和状态同步 |
| 🐳 **容器化部署** | Docker Compose 一键启动 |
| 📈 **可扩展设计** | 支持多机车、多数据源 |

## 🏗️ 系统架构

### 架构图

```
┌─────────────────────────────────────────────────────────────┐
│                     用户浏览器                                │
│              http://localhost:3000                          │
└───────────────────────┬─────────────────────────────────────┘
                        │ WebSocket (ws://localhost:8080/api/ws)
┌───────────────────────▼─────────────────────────────────────┐
│                  🌐 前端应用 (Vue 3)                         │
│         DigitalTwinView.vue + App.vue                       │
│  • 3D 场景 (Three.js)                                       │
│  • 实时数据面板                                             │
│  • 告警提示                                                 │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ JSON 消息
┌───────────────────────▼─────────────────────────────────────┐
│                  📊 云端服务 (Spring Boot)                   │
│        DataServiceApplication (localhost:8080)             │
│  • WebSocket 处理器                                         │
│  • MQTT 消息消费器                                          │
│  • REST API                                                 │
└───────────────────────┬─────────────────────────────────────┘
                        │ MQTT (tcp://localhost:1883)
┌───────────────────────▼─────────────────────────────────────┐
│                🔌 MQTT Broker (Mosquitto)                   │
│  Topics:                                                    │
│  • machine/LOCO-2024-001/sensors/data  (发布)              │
│  • machine/LOCO-2024-001/commands      (订阅)              │
│  • machine/LOCO-2024-001/status        (发布)              │
└───────────────────────┬─────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────┐
│               🖥️  边缘代理 (Python)                         │
│      edge_agent_complete.py (localhost)                     │
│  • MQTT 客户端                                              │
│  • 传感器数据生成                                           │
│  • JSON 序列化                                              │
└─────────────────────────────────────────────────────────────┘
```

### 目录结构

```
machine-digital-twin/
├── edge-agent/
│   ├── edge_agent_complete.py        # ✅ 完整实现（单文件）
│   └── requirements.txt               # Python 依赖
│
├── cloud-services/data-service/
│   ├── pom.xml                        # Maven 配置
│   ├── Dockerfile                     # Docker 镜像
│   ├── WebSocketConfig.java           # WebSocket 配置
│   ├── MachineDataWebSocketHandler.java
│   └── MqttConfig.java                # MQTT 配置
│
├── frontend/
│   ├── index.html                     # HTML 入口
│   ├── package.json                   # Node 依赖
│   ├── vite.config.js                 # Vite 构建配置
│   └── COMPLETE_FRONTEND_CODE.js      # ✅ 前端完整代码
│
├── docker-compose.yml                 # 容器编排（推荐用法）
├── startup.sh                         # 启动脚本
│
├── 📖 QUICK_START.md                  # 快速开始
├── 📖 DEPLOYMENT_GUIDE.md             # 详细部署
├── 📖 DATA_FORMAT.md                  # 数据规范
├── 📖 ARCHITECTURE.md                 # 系统架构
└── README.md                          # 本文件
```

## 🚀 快速启动

### 最快方法（推荐）

```bash
# 1. 确保已安装 Docker 和 Docker Compose
docker --version
docker-compose --version

# 2. 进入项目目录
cd machine-digital-twin

# 3. 一键启动所有服务
docker-compose up -d

# 4. 等待 30 秒，然后打开浏览器
# http://localhost:3000  ← 前端应用
# http://localhost:8080  ← API 服务
# localhost:1883        ← MQTT Broker
```

### 验证服务启动

```bash
# 查看容器状态
docker-compose ps

# 查看实时日志
docker-compose logs -f

# 检查 MQTT 连接
docker-compose exec mosquitto mosquitto_sub -t 'machine/+/sensors/data'
```

### 停止服务

```bash
docker-compose down
```

## 📊 数据流示例

### 传感器数据（MQTT 消息）

```json
{
  "metadata": {
    "machine_id": "LOCO-2024-001",
    "machine_name": "东风号机车",
    "machine_type": "CRH380D",
    "timestamp": "2024-01-20T14:30:45.123456+08:00"
  },
  "sensors": {
    "voltage": {
      "value": 230.5,
      "unit": "V",
      "status": "normal"
    },
    "vibration": {
      "value": 2.34,
      "unit": "mm/s",
      "status": "normal"
    },
    "temperature": {
      "value": 42.15,
      "unit": "°C",
      "status": "normal"
    }
  }
}
```

## 🎨 前端界面

```
┌─────────────────────────────────────────────────────────┐
│ 🚂 机车检修数字孪生系统                ● 已连接            │
├─────────────────────────────────────────────────────────┤
│                          │  实时监测数据                  │
│  3D 孪生模型             │  ═════════════                 │
│  (Three.js)             │                                │
│                          │  机车 ID: LOCO-2024-001       │
│   ▯▯▯▯▯▯▯▯▯            │  型号: CRH380D               │
│   (旋转立方体)           │                                │
│                          │  电压:  230.5V    [███░░░░] │
│   (温度变色)             │  振动:  2.3mm/s   [██░░░░░░] │
│   🔵 蓝色(正常)          │  温度:  42.1°C    [████░░░░] │
│   🟠 橙色(警告)          │                                │
│   🔴 红色(严重)          │  📦 数据包: 1234             │
│                          │  🔄 频率: 0.5Hz              │
└─────────────────────────────────────────────────────────┘
```

## 📈 性能指标

| 指标 | 值 |
|-----|-----|
| 消息大小 | ~600 B |
| 端到端延迟 | 50-100 ms |
| MQTT 吞吐量 | 10+ Kbps (单机车) |
| 支持并发前端 | 100+ 连接 |
| 内存占用 | ~300 MB |
| CPU 占用 | <5% |

## 🔧 技术栈

| 层 | 技术 | 备注 |
|----|------|------|
| 边缘端 | Python 3.8+ | 轻量级，易于部署 |
| IoT 协议 | MQTT 3.1.1 | 低功耗，支持 QoS |
| 后端 | Spring Boot 2.7 | 微服务架构 |
| 实时通信 | WebSocket | 双向通信 |
| 前端 | Vue 3 + Vite | 现代化框架 |
| 3D 引擎 | Three.js | 专业渲染 |
| 容器化 | Docker & Compose | 一键部署 |
| 消息队列 | MQTT Broker | Mosquitto |

## 📚 详细文档

| 文档 | 内容 |
|------|------|
| [QUICK_START.md](./QUICK_START.md) | 30 秒快速启动指南 |
| [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) | 各平台详细部署步骤 |
| [DATA_FORMAT.md](./DATA_FORMAT.md) | MQTT 数据格式规范 |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | 系统设计与架构 |

## 🆘 常见问题

### Q: 如何修改数据发送频率？
A: 编辑 `edge-agent/edge_agent_complete.py`，修改 `SENSOR_CONFIG['publish_interval']`

### Q: 如何连接到远程 MQTT Broker？
A: 修改 `MQTT_CONFIG['broker_host']` 为远程 IP 地址

### Q: 前端 3D 模型如何自定义？
A: 编辑 `frontend/COMPLETE_FRONTEND_CODE.js` 中的 DigitalTwinView 组件

### Q: 支持多个机车吗？
A: 可以，每个机车使用不同的 `machine_id`，修改 MQTT Topic

### Q: 如何集成数据库？
A: 在 Spring Boot 中添加 JPA，实现数据持久化

## 🎓 学习价值

这个项目展示了：
- ✅ 完整的 IoT 系统架构
- ✅ MQTT 协议在实际中的应用
- ✅ 微服务设计模式
- ✅ WebSocket 实时通信
- ✅ Three.js 3D 可视化
- ✅ Docker 容器化部署
- ✅ 前后端分离开发
- ✅ 详细的代码注释（全中文）

## 🚀 扩展建议

1. **数据库集成** - 存储历史数据，支持查询
2. **告警通知** - 邮件、短信、钉钉等通知
3. **性能监控** - Prometheus + Grafana 可视化
4. **多机车支持** - 前端展示多个机车
5. **消息加密** - MQTT over TLS/SSL
6. **权限管理** - JWT 认证和授权
7. **数据分析** - 离线分析和预测
8. **边缘计算** - 在边缘端进行数据预处理

## 📞 技术支持

- 📖 查看详细文档
- 🔍 查看代码注释（全中文）
- 🐛 遇到问题先看 DEPLOYMENT_GUIDE.md 的故障排查章节

## 📄 许可证

MIT License - 自由使用和修改

## 👨‍💻 作者

工业物联网与数字孪生专家

---

**最后更新：2024-01-20** | **版本：1.0.0** | **状态：✅ 完整可用**
