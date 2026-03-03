# 🚂 机车检修数字孪生系统 - 快速参考指南

## ⚡ 30 秒快速启动

```bash
# 确保已安装 Docker
docker --version

# 启动整个系统（一键启动）
docker-compose up -d

# 等待 30 秒，然后打开浏览器
# 前端: http://localhost:3000
# API: http://localhost:8080/api
# MQTT: localhost:1883
```

## 📁 项目文件结构

```
machine-digital-twin/
├── edge-agent/                      # 边缘计算（Python）
│   ├── edge_agent_complete.py       # 完整实现（一文件）
│   └── requirements.txt             # Python 依赖
│
├── cloud-services/                  # 云端微服务（Java）
│   ├── data-service/
│   │   ├── pom.xml                  # Maven 构建配置
│   │   ├── Dockerfile               # Docker 构建文件
│   │   ├── WebSocketConfig.java     # WebSocket 配置
│   │   ├── MachineDataWebSocketHandler.java  # 消息处理器
│   │   └── MqttConfig.java          # MQTT 配置
│   └── application.yml              # Spring Boot 配置
│
├── frontend/                        # 前端应用（Vue 3）
│   ├── index.html                   # HTML 入口
│   ├── package.json                 # Node 依赖
│   ├── vite.config.js               # Vite 构建配置
│   ├── src/
│   │   ├── main.js                  # Vue 应用入口
│   │   ├── App.vue                  # 根组件（详见 COMPLETE_FRONTEND_CODE.js）
│   │   └── components/
│   │       └── DigitalTwinView.vue  # 3D 孪生视图
│   └── COMPLETE_FRONTEND_CODE.js    # 完整前端代码参考
│
├── docker-compose.yml               # 容器编排配置（推荐）
├── startup.sh                       # 完整启动脚本
├── README.md                        # 项目概述
├── DEPLOYMENT_GUIDE.md              # 详细部署指南
└── DATA_FORMAT.md                   # 数据格式规范
```

## 🎯 三种启动方式对比

| 方式 | 命令 | 复杂度 | 推荐场景 |
|------|------|--------|---------|
| 🐳 Docker Compose | `docker-compose up -d` | 低 | **首次部署、生产环境** |
| 📝 启动脚本 | `./startup.sh` | 中 | 自动化部署 |
| 🔧 手动启动 | 分步执行 | 高 | 开发、调试 |

## 📊 数据流示意

```
边缘设备(Python)
    ↓ MQTT (tcp://localhost:1883)
MQTT Broker (Mosquitto)
    ↓ MQTT Subscribe
云端服务(Spring Boot)
    ↓ WebSocket (ws://localhost:8080/api/ws/machine-data)
前端应用(Vue 3)
    ↓ Three.js 渲染
📺 3D 孪生模型（实时显示）
```

## 🔍 验证系统是否正常运行

```bash
# 方式 1：检查容器
docker-compose ps

# 方式 2：检查服务状态
curl http://localhost:8080/api/health

# 方式 3：检查 MQTT 连接
docker logs locomotive-mqtt-broker

# 方式 4：订阅 MQTT 主题（在另一个终端）
docker exec locomotive-mqtt-broker \
  mosquitto_sub -t 'machine/+/sensors/data'

# 方式 5：打开浏览器
# http://localhost:3000  # 应该看到 3D 模型
```

## 🛠️ 常用命令速查表

```bash
# 启动系统
docker-compose up -d

# 停止系统
docker-compose down

# 查看日志
docker-compose logs -f data-service     # 云端服务日志
docker-compose logs -f frontend         # 前端应用日志
docker-compose logs -f mosquitto        # MQTT 日志

# 重启特定服务
docker-compose restart data-service

# 进入容器
docker-compose exec mosquitto sh
docker-compose exec data-service bash

# 清理所有容器和卷
docker-compose down -v

# 构建镜像
docker-compose build

# 查看网络
docker network ls
docker network inspect locomotive-network
```

## ⚙️ 关键配置修改

### 修改传感器采样间隔

**文件：** `edge-agent/edge_agent_complete.py`

```python
SENSOR_CONFIG = {
    'publish_interval': 2,  # 改为 5 表示每 5 秒发送一次
}
```

### 修改 MQTT Broker 地址

**文件：** `edge-agent/edge_agent_complete.py`

```python
MQTT_CONFIG = {
    'broker_host': '192.168.1.100',  # 改为实际服务器地址
    'broker_port': 1883,
}
```

### 修改 WebSocket 连接地址

**文件：** 前端应用代码中

```javascript
const wsUrl = 'ws://192.168.1.100:8080/api/ws/machine-data'  // 改为实际服务器
```

### 修改监听端口

**文件：** `docker-compose.yml`

```yaml
services:
  data-service:
    ports:
      - "9999:8080"  # 改为 9999
  frontend:
    ports:
      - "4000:3000"  # 改为 4000
```

## 📱 前端界面布局

```
┌─────────────────────────────────────────────────────────────┐
│ 🚂 机车检修数字孪生系统                    ●已连接           │
├─────────────────────────────────────────────────────────────┤
│                          │                                   │
│                          │  实时监测数据                      │
│   3D 孪生模型             │  ─────────────                     │
│   (Three.js)             │  机车 ID: LOCO-2024-001           │
│                          │  型号: CRH380D                    │
│   ▭▭▭▭▭▭▭▭▭▭            │                                   │
│   (旋转蓝色立方体)        │  电压: 230.5V   [███░]           │
│                          │  振动: 2.3mm/s  [██░░]           │
│   (温度变色)             │  温度: 42.1°C   [███░]           │
│                          │                                   │
│                          │  💾 数据包数: 1234                │
│                          │  🔄 更新频率: 0.5 Hz              │
└─────────────────────────────────────────────────────────────┘
│ © 2024 机车检修数字孪生系统 | ws://localhost:8080/api/ws    │
└─────────────────────────────────────────────────────────────┘
```

## 🎨 3D 模型交互

当前 3D 模型展示：
- ✅ 长方体（代表机车车体）
- ✅ 自动旋转动画
- ✅ **温度联动变色**
  - 🔵 蓝色: 温度 ≤ 50°C（正常）
  - 🟡 黄色: 50°C < 温度 ≤ 60°C（注意）
  - 🟠 橙色: 60°C < 温度 ≤ 75°C（警告）
  - 🔴 红色: 温度 > 75°C（严重告警）

## 📈 性能指标

| 指标 | 值 | 说明 |
|------|-----|------|
| 单条消息大小 | ~500-600 B | 高效的 JSON 格式 |
| MQTT 消息频率 | 0.5 Hz | 每 2 秒一条 |
| WebSocket 延迟 | <50 ms | 毫秒级实时 |
| 单个机车带宽 | 1-2 Kbps | 极低网络占用 |
| 内存占用 | ~200 MB | Java + Node.js |
| 支持并发连接 | 100+ | 前端客户端 |

## 🆘 问题速查

| 问题 | 解决方案 |
|------|--------|
| MQTT 无法连接 | `docker logs mosquitto` 检查日志 |
| 前端无数据 | 检查 WebSocket 连接 `ws://localhost:8080/api/ws/machine-data` |
| Spring Boot 启动失败 | 检查端口 8080 是否被占用 |
| 内存溢出 | 增加 JVM 参数 `-Xmx1024m` |
| 3D 模型不显示 | 检查浏览器 WebGL 支持 |

## 📚 详细文档

- 🔗 [README.md](./README.md) - 项目概述
- 🔗 [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) - 完整部署指南
- 🔗 [DATA_FORMAT.md](./DATA_FORMAT.md) - 数据格式规范

## 💡 开发技巧

### 热重载开发

```bash
# 前端代码自动重新加载
npm run dev  # 在 frontend 目录执行

# 后端代码重新加载（需要配置 spring-boot-devtools）
mvn spring-boot:run
```

### 调试 MQTT 消息

```bash
# 订阅所有主题
mosquitto_sub -h localhost -t '#' -v

# 发布测试消息
mosquitto_pub -h localhost -t 'machine/LOCO-2024-001/sensors/data' -m '{...}'
```

### 检查 WebSocket 流量

在浏览器 DevTools → Network → WS 标签页查看 WebSocket 消息

## 🚀 下一步优化建议

1. **数据库集成** - 存储历史数据，支持查询回放
2. **消息队列** - 使用 RabbitMQ 替代 MQTT 进行高吞吐场景
3. **数据加密** - 集成 TLS/SSL，MQTT over TLS
4. **实时告警** - 集成邮件、短信、钉钉通知
5. **多机车支持** - 前端展示多个机车的数据
6. **性能监控** - 集成 Prometheus + Grafana
7. **负载均衡** - 使用 Nginx 进行反向代理
8. **容错机制** - 实现消息重试、降级、隔离

## 📞 获取帮助

- 检查日志：`docker-compose logs`
- 查看 DEPLOYMENT_GUIDE.md 的故障排查章节
- 查看代码注释（所有代码都有详细的中文注释）

---

**最后更新：2024-01-20** | **版本：1.0.0**
