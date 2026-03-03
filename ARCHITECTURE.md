# 🏗️ 系统架构详解文档

## 目录

1. [整体架构](#整体架构)
2. [边缘端设计](#边缘端设计)
3. [云端设计](#云端设计)
4. [前端设计](#前端设计)
5. [通信协议详解](#通信协议详解)
6. [数据流追踪](#数据流追踪)

---

## 整体架构

### 微服务架构图

```
┌────────────────────────────────────────────────────────────────┐
│                      互联网 / 内网 / 专网                         │
└────────────────────────────────────────────────────────────────┘
                              ▲
                              │
        ┌─────────────────────┼──────────────────────┐
        │                     │                      │
        ▼                     ▼                      ▼
    ┌────────┐          ┌──────────┐          ┌──────────┐
    │浏览器/APP│          │ 移动App  │          │第三方系统 │
    │(Web)   │          │          │          │(接入)    │
    └────────┘          └──────────┘          └──────────┘
        │                     │                      │
        └─────────────────────┼──────────────────────┘
                              │ HTTPS/WebSocket
        ┌─────────────────────▼──────────────────────┐
        │                                            │
        │        🌐 API Gateway (可选)                │
        │     (Nginx/Kong/Spring Cloud Gateway)     │
        │                                            │
        └──────────────┬──────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
        ▼                             ▼
    ┌───────────────┐         ┌───────────────┐
    │  REST API     │         │  WebSocket    │
    │  /api/v1/...  │         │  /api/ws/...  │
    └───────────────┘         └───────────────┘
        │                             │
        └──────────────┬──────────────┘
                       │ Spring Boot
        ┌──────────────▼──────────────┐
        │                             │
        │     📊 Data Service          │
        │  (Spring Cloud 微服务)      │
        │                             │
        │  • MQTT 订阅器              │
        │  • 数据处理引擎             │
        │  • WebSocket 推送器         │
        │  • 业务逻辑服务            │
        │                             │
        └──────────────┬──────────────┘
                       │ MQTT Protocol
        ┌──────────────▼──────────────┐
        │                             │
        │    🔌 MQTT Message Broker    │
        │      (Eclipse Mosquitto)    │
        │                             │
        │  Topics:                    │
        │  • machine/+/sensors/data   │
        │  • machine/+/commands       │
        │  • machine/+/status         │
        │                             │
        └──────────────┬──────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
        ▼                             ▼
    ┌────────────┐          ┌──────────────┐
    │  边缘代理  │          │  其他发布者  │
    │ (Python)   │          │  (传感器等) │
    │            │          │             │
    │• MQTT发布  │          │• 数据上报   │
    │• 数据采集  │          │• 状态推送   │
    │• 算法处理  │          │             │
    └────────────┘          └──────────────┘
        │
        │ (modbus/TCP/UDP/CAN)
        ▼
    ┌───────────────────┐
    │  PLC/传感器/控制器 │
    │                   │
    │  • 电压传感器     │
    │  • 温度传感器     │
    │  • 振动传感器     │
    │  • 其他仪器       │
    └───────────────────┘
```

### 核心组件

| 组件 | 技术栈 | 功能 | 可扩展性 |
|------|--------|------|---------|
| 边缘端 | Python 3.8+ | 数据采集、MQTT 发布 | ⭐⭐⭐ |
| MQTT Broker | Eclipse Mosquitto | 消息路由、订阅管理 | ⭐⭐⭐⭐ |
| 云端服务 | Spring Boot 2.7 | 数据处理、业务逻辑 | ⭐⭐⭐⭐ |
| 前端应用 | Vue 3 + Three.js | 3D 可视化、交互 | ⭐⭐⭐⭐⭐ |
| 容器化 | Docker + Docker Compose | 部署编排 | ⭐⭐⭐⭐ |

---

## 边缘端设计

### 架构设计

```
edge_agent_complete.py
│
├─ MQTT 客户端 (MQTTClient)
│  ├─ 连接管理
│  ├─ 消息发布
│  ├─ 主题订阅
│  └─ 回调处理
│
├─ 传感器模拟器 (SensorSimulator)
│  ├─ 随机游走算法（平滑数据）
│  ├─ 传感器数据生成
│  ├─ JSON 序列化
│  └─ 状态判断
│
└─ 边缘代理 (EdgeAgent)
   ├─ 初始化
   ├─ 主循环
   ├─ 信号处理
   └─ 优雅关闭
```

### 传感器数据生成算法

```python
# 随机游走（Random Walk）- 产生平滑的数据变化
new_value = current_value + random.uniform(-Δ, +Δ)
new_value = clamp(new_value, min, max)

# 例如：电压变化
# 当前: 230.5V
# 变化: -0.5V ~ +0.5V
# 新值: 230.5 - 0.3 = 230.2V
```

### 优点
- ✅ 轻量级（<50MB 内存）
- ✅ 低延迟（毫秒级）
- ✅ 易于部署（单文件 Python）
- ✅ 易于扩展（模块化设计）
- ✅ 支持多协议（MQTT、Modbus、TCP）

---

## 云端设计

### Spring Boot 微服务架构

```
DataServiceApplication (main)
│
├─ WebSocketConfig
│  └─ MachineDataWebSocketHandler
│     ├─ 连接管理
│     ├─ 消息广播
│     └─ 会话管理
│
├─ MqttConfig
│  ├─ MQTT 客户端工厂
│  ├─ 入站消息适配器
│  └─ 消息处理器
│
├─ Rest Controller (可选)
│  ├─ /api/health
│  ├─ /api/machines
│  ├─ /api/data/history
│  └─ /api/commands/send
│
├─ Service 层
│  ├─ MachineService
│  ├─ DataService
│  └─ AlertService
│
└─ Repository 层 (可选)
   └─ JPA/ORM 数据持久化
```

### 核心流程

```
MQTT 消息到达
    ↓
@ServiceActivator 触发
    ↓
消息处理器接收
    ↓
解析 JSON 并验证
    ↓
业务逻辑处理
    ↓
广播到所有 WebSocket 连接
    ↓
前端应用接收并更新 UI
```

### 技术特点
- ✅ 基于 Spring Cloud 生态
- ✅ 支持微服务拆分
- ✅ 内置健康检查
- ✅ 支持分布式部署
- ✅ 完整的错误处理

---

## 前端设计

### Vue 3 应用架构

```
App.vue (根组件)
│
├─ Header 组件
│  ├─ 标题显示
│  └─ 连接状态指示
│
├─ Main Container
│  ├─ DigitalTwinView (3D 孪生)
│  │  ├─ Three.js Scene
│  │  ├─ Camera
│  │  ├─ Renderer
│  │  ├─ Lighting
│  │  └─ Locomotive Model
│  │
│  └─ Data Panel (数据面板)
│     ├─ 机车信息
│     ├─ 传感器数据显示
│     │  ├─ 电压表
│     │  ├─ 振动表
│     │  └─ 温度表
│     ├─ 告警面板
│     └─ 统计信息
│
├─ WebSocket 管理
│  ├─ 连接建立
│  ├─ 消息处理
│  ├─ 自动重连
│  └─ 错误处理
│
└─ Pinia Store (状态管理)
   ├─ Machine Store
   ├─ Sensor Store
   └─ Alert Store
```

### Three.js 3D 模型

```
Scene (场景)
│
├─ Lighting
│  ├─ AmbientLight (环境光)
│  └─ DirectionalLight (方向光)
│
├─ Geometry & Material
│  └─ Locomotive (机车)
│     ├─ 车体 (BoxGeometry)
│     ├─ 车轮 (CylinderGeometry)
│     └─ 灯 (SphereGeometry)
│
├─ Ground (地面)
│  └─ PlaneGeometry
│
├─ Camera
│  └─ PerspectiveCamera
│
└─ Renderer
   └─ WebGLRenderer
```

### 实时数据绑定

```javascript
// WebSocket 接收 → Vue 响应式更新 → Three.js 重新渲染

ws.onmessage = (event) => {
    // 1. 更新响应式数据
    machineData.temperature = data.temperature

    // 2. Vue 自动更新 UI
    // ✅ 数据面板显示新值
    // ✅ 警告指示灯变化

    // 3. Three.js 响应色彩变化
    twinView.updateLocomotiveColor(temperature)
    // ✅ 机车模型变色
}
```

---

## 通信协议详解

### MQTT 主题设计

```
Layer 1: Domain (域)
machine/
    ├─ 采集设备标识（具有等级结构）
    ├─ {machine_id}/
    │  ├─ sensors/
    │  │  └─ data        ← 传感器数据发布
    │  │
    │  ├─ commands       ← 命令订阅
    │  │
    │  ├─ status         ← 状态报告
    │  │
    │  └─ alarms         ← 告警推送

主题路由示例：
┌─────────────────────────────────────────┐
│ machine/LOCO-2024-001/sensors/data      │ 发布
│ machine/LOCO-2024-002/sensors/data      │ 发布
│ machine/+/sensors/data                   │ 订阅所有
│ machine/LOCO-2024-001/commands          │ 订阅
│ machine/LOCO-2024-001/status            │ 发布
└─────────────────────────────────────────┘
```

### WebSocket 帧格式

```
连接建立:
    Client → Server: WebSocket Handshake
    Server → Client: 101 Switching Protocols

消息传输 (JSON):
    {
        "metadata": {...},
        "sensors": {...},
        "statistics": {...}
    }

连接关闭:
    Client/Server → 发送 Close Frame
```

### QoS 级别对比

```
QoS 0: Fire and Forget (发即忘)
├─ 消息最多传递一次
├─ 可能丢失
└─ 最快速度 ✓✓✓

QoS 1: At Least Once (至少一次)
├─ 消息至少传递一次
├─ 可能重复
└─ 中等速度 ✓✓

QoS 2: Exactly Once (恰好一次)
├─ 消息恰好传递一次
├─ 不重复、不丢失
└─ 最慢速度 ✓
```

---

## 数据流追踪

### 完整的数据链路追踪

```
[T=0ms] 边缘设备采集传感器数据
        │ 电压: 230.5V, 振动: 2.3mm/s, 温度: 42.1°C
        │
[T=10ms] 序列化为 JSON
        │ Size: ~600 bytes
        │
[T=20ms] MQTT Publish
        │ Topic: machine/LOCO-2024-001/sensors/data
        │ QoS: 1, Retain: false
        │
[T=30ms] Mosquitto Broker 接收
        │ 消息入队
        │ 触发订阅者回调
        │
[T=40ms] Spring Boot 应用接收
        │ @ServiceActivator 激活
        │ 消息处理器处理
        │
[T=50ms] 业务逻辑处理
        │ 数据验证
        │ 告警检查
        │ 业务转换
        │
[T=60ms] WebSocket 广播
        │ 遍历所有连接
        │ 发送消息给每个客户端
        │
[T=80ms] 前端接收（最多 N 个客户端）
        │ JSON.parse 解析
        │ Vue 数据绑定
        │ 组件自动更新
        │
[T=100ms] Three.js 重新渲染
        │ 更新材质颜色
        │ 刷新 Canvas
        │ 完整显示
```

### 端到端延迟分析

```
总延迟 = 采集延迟 + 传输延迟 + 处理延迟 + 渲染延迟

采集延迟:        5-10ms    (Python)
MQTT 传输:       10-20ms   (网络)
Broker 处理:     5-10ms    (Mosquitto)
Spring 处理:     10-20ms   (Java)
WebSocket 发送:  5-10ms    (网络)
前端渲染:        10-30ms   (JavaScript + Three.js)
─────────────────────────
总计:            50-100ms  (毫秒级，满足实时需求)

对比参考：
• 人眼感知延迟: 100-200ms
• 实时系统要求: <50ms
• 我们的系统: ~80ms ✓
```

### 系统吞吐量分析

```
单个机车:
  数据大小: 600 字节
  发送频率: 0.5 Hz (2秒一次)
  带宽占用: 600 * 0.5 = 300 B/s ≈ 2.4 Kbps

10 个机车:
  总带宽: 2.4 * 10 = 24 Kbps

100 个机车:
  总带宽: 2.4 * 100 = 240 Kbps

1000 个机车:
  总带宽: 2.4 * 1000 = 2.4 Mbps
  (仍在 10 Mbps 内网带宽范围内)
```

---

## 🔒 安全考虑

### 当前版本（开发/演示）
- ✅ 本地网络部署
- ✅ 无身份验证
- ✅ 无数据加密

### 生产环境建议
```
• MQTT over TLS (端口 8883)
• WebSocket 使用 WSS (port 443)
• 添加用户名密码认证
• 实现 JWT Token 验证
• API 请求签名
• 定期安全审计
```

---

## 📈 可扩展性路径

```
当前版本 (v1.0)
├─ 单机部署
├─ 最多 10 个机车
└─ 本地网络

升级方案 (v2.0)
├─ Docker Swarm / Kubernetes
├─ 最多 100 个机车
├─ 支持公网访问
└─ 添加数据库存储

企业方案 (v3.0)
├─ 分布式 Spring Cloud
├─ 最多 10000+ 个机车
├─ 完整的微服务体系
├─ 消息队列 (RabbitMQ/Kafka)
├─ 大数据分析 (Spark/Flink)
└─ 数据湖 (HDFS)
```

---

**最后更新：2024-01-20** | **作者：IoT 架构师**
