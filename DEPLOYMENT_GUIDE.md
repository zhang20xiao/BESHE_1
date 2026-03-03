## 🚂 机车检修数字孪生系统 - 完全部署指南

### 📋 目录

1. [系统架构](#系统架构)
2. [前置条件](#前置条件)
3. [快速启动](#快速启动)
4. [详细配置](#详细配置)
5. [数据流验证](#数据流验证)
6. [故障排查](#故障排查)
7. [扩展开发](#扩展开发)

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                     机车检修数字孪生系统                          │
└─────────────────────────────────────────────────────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  边缘代理        │  │  云端数据服务    │  │  前端可视化      │
│  (Python)        │  │  (Java Spring)   │  │  (Vue 3 + 3D)    │
│                  │  │                  │  │                  │
│ • MQTT 客户端    │  │ • MQTT 订阅      │  │ • WebSocket      │
│ • 传感器模拟     │  │ • 数据处理       │  │ • Three.js 3D    │
│ • JSON 数据      │  │ • WebSocket 推送 │  │ • 实时渲染       │
└──────────────────┘  └──────────────────┘  └──────────────────┘
        │                       ▲                       ▲
        │                       │                       │
        └──────► MQTT ◄─────────┴──── WebSocket ◄──────┘
             (Topic Pattern)
```

### 通信协议

| 层级 | 协议 | 地址 | 描述 |
|-----|------|------|------|
| 边缘↔云端 | MQTT 3.1.1 | tcp://localhost:1883 | 轻量级 IoT 通信 |
| 云端↔前端 | WebSocket | ws://localhost:8080/api/ws | 实时双向通信 |
| 前端交互 | HTTP REST | http://localhost:8080/api | RESTful API |

---

## ✅ 前置条件

### 硬件要求
- CPU: 2核+
- 内存: 4GB+
- 磁盘: 5GB+

### 软件要求

#### 必装工具
```bash
# 检查命令
python3 --version      # Python 3.8+
java -version          # Java 11+
node --version         # Node.js 16+
docker --version       # Docker 20.10+
```

#### 安装指南

**Windows:**
```powershell
# 使用 Chocolatey
choco install python nodejs openjdk11 docker-desktop

# 或手动从官网下载安装
# Python: https://www.python.org
# Node.js: https://nodejs.org
# Java: https://www.oracle.com/java
# Docker: https://www.docker.com
```

**macOS:**
```bash
brew install python node openjdk@11 docker
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install -y python3 python3-venv nodejs openjdk-11-jdk docker.io
```

---

## 🚀 快速启动

### 方式一：完整自动启动（推荐）

```bash
# 进入项目根目录
cd /path/to/machine-digital-twin

# 赋予脚本执行权限（Linux/macOS）
chmod +x startup.sh

# 执行启动脚本
./startup.sh

# Windows 用户使用 PowerShell
# powershell -ExecutionPolicy Bypass -File startup.ps1
```

### 方式二：分步手动启动

#### 步骤 1：启动 MQTT Broker

```bash
# 使用 Docker 启动 Mosquitto
docker run -d --name mosquitto \
  -p 1883:1883 \
  -p 9001:9001 \
  eclipse-mosquitto

# 验证启动
docker logs mosquitto
```

#### 步骤 2：启动边缘代理

```bash
cd edge-agent

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate.bat

# 安装依赖
pip install -r requirements.txt

# 运行边缘代理
python3 edge_agent_complete.py
```

**输出示例：**
```
======================================================================
🚂 机车检修数字孪生系统 - 边缘代理启动
======================================================================
✓ 传感器数据将每 2 秒发送一次
✓ 发布主题: machine/LOCO-2024-001/sensors/data
======================================================================

[数据 #0001] 电压: 230.1V | 振动:  2.3mm/s | 温度: 40.2°C
[数据 #0002] 电压: 229.8V | 振动:  2.1mm/s | 温度: 40.5°C
[数据 #0003] 电压: 230.5V | 振动:  2.4mm/s | 温度: 40.3°C
...
```

#### 步骤 3：启动云端数据服务

```bash
cd cloud-services/data-service

# 使用 Maven 启动 Spring Boot（需要安装 Maven）
mvn clean spring-boot:run

# 或编译后运行
# mvn clean package
# java -jar target/data-service-1.0.0.jar
```

**输出示例：**
```
  .   ____          _            __ _ _
 /\\ / ___'_ __ _ _(_)_ __  __ _ \ \ \ \
( ( )\___ | '_ | '_| | '_ \/ _` | \ \ \ \
 \\/  ___)| |_)| | | | | || (_| |  ) ) ) )
  '  |____| .__|_| |_|_| |_|\__,_| / / / /
 =========|_|==============|_|===/_/_/_/
 :: Spring Boot ::  (v2.7.10)

2024-01-XX 10:00:00.000 INFO 12345 --- [ main] com.locomotive.DataServiceApplication
🚂 机车检修数字孪生系统 - 云端数据服务启动
✓ 数据服务启动成功
  - WebSocket 端点: ws://localhost:8080/api/ws/machine-data
  - 健康检查: http://localhost:8080/api/health
```

#### 步骤 4：启动前端应用

```bash
cd frontend

# 安装依赖
npm install

# 启动 Vite 开发服务器
npm run dev
```

**输出示例：**
```
  VITE v4.4.8  ready in 1234 ms

  ➜  Local:   http://localhost:3000/
  ➜  press h to show help
```

### 验证所有服务都已启动

```bash
# 检查 MQTT Broker
nc -zv localhost 1883

# 检查数据服务
curl http://localhost:8080/api/health

# 检查前端应用
curl http://localhost:3000
```

---

## ⚙️ 详细配置

### 边缘代理配置 (`edge-agent/edge_agent_complete.py`)

```python
# MQTT Broker 配置
MQTT_CONFIG = {
    'broker_host': 'localhost',      # 改为远程地址如 '192.168.1.100'
    'broker_port': 1883,             # 标准 MQTT 端口
    'client_id': 'locomotive_edge_agent_001',
    'keepalive': 60                  # 心跳间隔（秒）
}

# 传感器配置
SENSOR_CONFIG = {
    'machine_id': 'LOCO-2024-001',
    'machine_name': '东风号机车',
    'machine_type': 'CRH380D',
    'publish_interval': 2,           # 数据发送间隔（秒）
    'sensors': {
        'voltage': {'min': 220.0, 'max': 240.0},
        'vibration': {'min': 0.0, 'max': 10.0},
        'temperature': {'min': 20.0, 'max': 80.0}
    }
}
```

### 云端服务配置 (`application.yml`)

```yaml
spring:
  application:
    name: data-service

  # MQTT 配置
  integration:
    mqtt:
      client-factory: mqttClientFactory
      inbound:
        client-id: data_service_consumer_001
        topics: machine/+/sensors/data

# 服务器配置
server:
  port: 8080
  servlet:
    context-path: /api

# 日志配置
logging:
  level:
    root: INFO
    com.locomotive: DEBUG
```

### 前端配置 (`frontend/src/main.js`)

```javascript
// WebSocket 连接地址
const wsUrl = 'ws://localhost:8080/api/ws/machine-data'

// 可改为远程地址
// const wsUrl = 'ws://192.168.1.100:8080/api/ws/machine-data'
```

---

## 🔄 数据流验证

### 使用 MQTT 客户端工具验证

```bash
# 安装 MQTT CLI 工具（可选）
npm install -g mqtt-cli

# 订阅数据主题，实时查看消息
mqtt-cli sub -t 'machine/+/sensors/data' -h localhost -p 1883

# 输出示例：
# [{
#   "metadata": {
#     "machine_id": "LOCO-2024-001",
#     "timestamp": "2024-01-20T10:30:45.123456+08:00"
#   },
#   "sensors": {
#     "voltage": {"value": 230.5, "unit": "V", "status": "normal"},
#     "vibration": {"value": 2.3, "unit": "mm/s", "status": "normal"},
#     "temperature": {"value": 42.1, "unit": "°C", "status": "normal"}
#   }
# }]
```

### 检查 WebSocket 连接

```bash
# 使用 wscat 工具
npm install -g wscat

# 连接到 WebSocket
wscat -c ws://localhost:8080/api/ws/machine-data

# 应该能实时接收到类似的数据
```

### 前端开发工具调试

在浏览器控制台打开 DevTools：

```javascript
// 检查 WebSocket 连接
console.log('WebSocket 连接状态:', ws.readyState)

// 监控数据流
ws.onmessage = (event) => {
  console.log('接收数据:', JSON.parse(event.data))
}
```

---

## 🔧 故障排查

### 问题 1：MQTT Broker 无法连接

```bash
# 检查 Docker 容器是否运行
docker ps | grep mosquitto

# 查看容器日志
docker logs mosquitto

# 重启容器
docker restart mosquitto

# 测试连接
telnet localhost 1883
```

### 问题 2：Python 依赖安装失败

```bash
# 检查 pip 版本
pip --version

# 升级 pip
pip install --upgrade pip

# 清除缓存后重新安装
pip install -r requirements.txt --no-cache-dir

# 查看具体错误
pip install -r requirements.txt -v
```

### 问题 3：Java 应用无法启动

```bash
# 检查 Java 版本
java -version

# 检查端口是否被占用
lsof -i :8080  # macOS/Linux
netstat -ano | findstr :8080  # Windows

# 杀死占用进程
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### 问题 4：WebSocket 连接失败

```bash
# 检查防火墙
# Windows: 打开 Defender 防火墙 → 允许应用通过防火墙
# Linux: sudo ufw allow 8080

# 检查跨域问题（浏览器控制台）
# 确保前端配置的 WebSocket URL 正确

# 查看服务器日志
tail -f cloud-services/data-service/*.log
```

### 问题 5：内存/性能问题

```bash
# 监控 Java 应用内存
jps -l  # 查看 Java 进程
jstat -gc -h5 <PID> 1000  # 监控 GC

# 修改 JVM 参数
java -Xmx1024m -Xms512m -jar data-service-1.0.0.jar

# 对于 Maven
MAVEN_OPTS="-Xmx1024m" mvn clean spring-boot:run
```

---

## 🚀 扩展开发

### 添加新的传感器

```python
# 在 edge_agent_complete.py 的 SensorSimulator 中添加

def generate_sensor_data(self):
    # ... 现有代码 ...

    # 添加新传感器：电流
    self._current_amperage += random.uniform(-0.1, 0.1)
    self._current_amperage = max(0, min(100, self._current_amperage))

    return {
        # ... 现有数据 ...
        'amperage': round(self._current_amperage, 2)
    }
```

### 添加告警规则

```python
# 在 SensorSimulator 中添加状态判断
def _get_amperage_status(self, amperage: float) -> str:
    if amperage > 90:
        return 'critical'
    elif amperage > 70:
        return 'warning'
    return 'normal'
```

### 扩展 3D 模型

```javascript
// 在 DigitalTwinView.vue 中添加更多 Three.js 对象

// 添加车轮
const wheelGeometry = new THREE.CylinderGeometry(0.8, 0.8, 0.3, 32)
const wheelMaterial = new THREE.MeshStandardMaterial({ color: 0x222222 })

for (let i = -1; i <= 1; i++) {
  const wheel = new THREE.Mesh(wheelGeometry, wheelMaterial)
  wheel.position.z = i * 1
  locomotive.add(wheel)
}

// 添加车头灯
const headlightGeometry = new THREE.SphereGeometry(0.3, 32, 32)
const headlightMaterial = new THREE.MeshStandardMaterial({ color: 0xffff00 })
const headlight = new THREE.Mesh(headlightGeometry, headlightMaterial)
headlight.position.set(2, 1.5, 0)
locomotive.add(headlight)
```

### 集成数据库存储

```java
// 在 Spring Boot 中添加 JPA
@Entity
@Table(name = "machine_data")
public class MachineData {
    @Id
    @GeneratedValue
    private Long id;

    private String machineId;
    private Double voltage;
    private Double vibration;
    private Double temperature;
    private LocalDateTime timestamp;

    // getters/setters...
}

// 自动保存数据到数据库
@Repository
public interface MachineDataRepository extends JpaRepository<MachineData, Long> {
}
```

---

## 📞 常见问题 FAQ

**Q: 如何修改数据发送频率？**
A: 修改 `SENSOR_CONFIG['publish_interval']` 的值（单位：秒）

**Q: 如何连接到远程 MQTT Broker？**
A: 修改 `MQTT_CONFIG['broker_host']` 为远程 IP 地址或域名

**Q: 前端 3D 模型如何自定义？**
A: 编辑 `DigitalTwinView.vue` 中的 Three.js 代码，修改几何体、材质和颜色

**Q: 如何添加历史数据查询？**
A: 集成数据库（PostgreSQL/MySQL），编写查询接口

**Q: 系统能支持多个机车吗？**
A: 可以，修改 MQTT Topic 为 `machine/{machine_id}/sensors/data`，每个机车使用不同的 ID

---

## 📚 相关资源

- [MQTT 规范](https://mqtt.org)
- [Spring Boot 文档](https://spring.io/projects/spring-boot)
- [Vue 3 官方文档](https://vuejs.org)
- [Three.js 文档](https://threejs.org)
- [Docker 文档](https://docs.docker.com)

---

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

## 👨‍💼 技术支持

如有问题，请提交 Issue 或联系技术团队。

**最后更新：2024-01-20**
