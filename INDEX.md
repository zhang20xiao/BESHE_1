# 📚 文档与资源索引

## 🎯 我应该从哪里开始？

### 🚀 快速启动（5 分钟）
1. 阅读 **[QUICK_START.md](./QUICK_START.md)** - 30 秒启动指南
2. 运行 `docker-compose up -d`
3. 打开浏览器 http://localhost:3000

### 📖 详细学习（30 分钟）
1. 阅读 **[README.md](./README.md)** - 项目概述
2. 查看 **[ARCHITECTURE.md](./ARCHITECTURE.md)** - 系统架构
3. 理解数据流和设计思想

### 🔧 部署到生产（1 小时）
1. 阅读 **[DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)** - 详细部署
2. 根据平台选择合适的启动方式
3. 参考故障排查章节

### 🤝 数据对接（需要时）
1. 查看 **[DATA_FORMAT.md](./DATA_FORMAT.md)** - 数据格式规范
2. 参考 JSON 示例代码
3. 参考 Python/JavaScript 代码示例

---

## 📁 文件位置速查

### 核心源代码

| 文件 | 位置 | 说明 |
|------|------|------|
| 完整边缘代理 | `edge-agent/edge_agent_complete.py` | Python 一文件实现 |
| Spring Boot 配置 | `cloud-services/data-service/` | 4 个 Java 文件 |
| 前端完整代码 | `frontend/COMPLETE_FRONTEND_CODE.js` | Vue 3 + Three.js |
| 容器编排 | `docker-compose.yml` | Docker Compose 配置 |
| 自动启动脚本 | `startup.sh` | Bash 启动脚本 |

### 文档文件

| 文档 | 位置 | 内容 |
|------|------|------|
| 快速开始 | `QUICK_START.md` | 30 秒快速启动 |
| 详细部署 | `DEPLOYMENT_GUIDE.md` | 各平台部署详情 |
| 数据格式 | `DATA_FORMAT.md` | MQTT 消息格式 |
| 系统架构 | `ARCHITECTURE.md` | 架构设计详解 |
| 交付清单 | `DELIVERY_CHECKLIST.md` | 项目验收清单 |
| 项目总结 | `PROJECT_SUMMARY.md` | 完成情况总结 |
| 项目概述 | `README.md` | 快速导航 |
| **本文件** | `INDEX.md` | 资源索引 |

---

## 🎓 按学习阶段

### 初级（快速体验）
**目标：** 快速看到系统运行效果

1. `QUICK_START.md` → 30 秒启动
2. `README.md` → 了解项目
3. 打开浏览器看 3D 模型

**预期时间：** 5 分钟

### 中级（深入理解）
**目标：** 理解系统设计和数据流

1. `ARCHITECTURE.md` → 系统架构
2. `DATA_FORMAT.md` → 数据规范
3. 阅读源代码注释
4. 跟踪数据流动

**预期时间：** 1-2 小时

### 高级（二次开发）
**目标：** 能够扩展和修改系统

1. `DEPLOYMENT_GUIDE.md` → 深入理解配置
2. 修改源代码参数
3. 添加新功能
4. 部署到生产环境

**预期时间：** 4-8 小时

---

## 💡 按任务分类

### 我想要...

#### 快速启动系统
```
QUICK_START.md → docker-compose up -d
```

#### 在 Windows/Mac/Linux 部署
```
DEPLOYMENT_GUIDE.md → 前置条件 → 快速启动 → 详细配置
```

#### 理解系统如何工作
```
README.md → ARCHITECTURE.md → 源代码注释
```

#### 修改数据发送频率
```
edge-agent/edge_agent_complete.py:
SENSOR_CONFIG['publish_interval'] = 5  # 改为 5 秒
```

#### 修改 MQTT Broker 地址
```
edge-agent/edge_agent_complete.py:
MQTT_CONFIG['broker_host'] = '192.168.1.100'  # 远程地址
```

#### 修改前端 WebSocket 地址
```
frontend/COMPLETE_FRONTEND_CODE.js:
const wsUrl = 'ws://192.168.1.100:8080/api/ws/machine-data'
```

#### 自定义 3D 模型
```
frontend/COMPLETE_FRONTEND_CODE.js → DigitalTwinView.vue 部分
```

#### 添加新的传感器
```
edge-agent/edge_agent_complete.py:
class SensorSimulator → generate_sensor_data() 方法
```

#### 集成数据库
```
DEPLOYMENT_GUIDE.md → 扩展开发 → 集成数据库存储
```

#### 理解数据格式
```
DATA_FORMAT.md → 消息有效负载 → 示例代码
```

#### 故障排查
```
DEPLOYMENT_GUIDE.md → 故障排查 → 问题速查
```

---

## 🔍 快速查询

### 关键概念

| 概念 | 解释位置 | 快速答案 |
|------|--------|---------|
| MQTT | ARCHITECTURE.md | 轻量级 IoT 协议 |
| QoS | DATA_FORMAT.md | 消息传递保障级别 |
| WebSocket | ARCHITECTURE.md | 实时双向通信 |
| 主题 (Topic) | DATA_FORMAT.md | MQTT 消息分类方式 |
| 数字孪生 | README.md | 物理对象的虚拟模型 |
| 微服务 | ARCHITECTURE.md | 独立可部署的服务 |

### 常见问题

| 问题 | 答案位置 |
|-----|---------|
| 如何启动系统？ | QUICK_START.md |
| 系统无法连接 MQTT | DEPLOYMENT_GUIDE.md → 故障排查 |
| WebSocket 连接失败 | DEPLOYMENT_GUIDE.md → 故障排查 |
| 如何修改配置？ | QUICK_START.md → 关键配置修改 |
| 数据格式是什么？ | DATA_FORMAT.md |
| 如何扩展功能？ | DEPLOYMENT_GUIDE.md → 扩展开发 |
| 支持多机车吗？ | README.md / DEPLOYMENT_GUIDE.md |
| 如何集成数据库？ | DEPLOYMENT_GUIDE.md → 扩展开发 |

### 代码位置

| 需要修改 | 文件位置 |
|---------|---------|
| MQTT 参数 | `edge-agent/edge_agent_complete.py` 顶部 |
| 传感器算法 | `edge-agent/edge_agent_complete.py` → SensorSimulator |
| Spring Boot 配置 | `cloud-services/data-service/` 各文件 |
| 前端 UI | `frontend/COMPLETE_FRONTEND_CODE.js` → App.vue |
| 3D 模型 | `frontend/COMPLETE_FRONTEND_CODE.js` → DigitalTwinView.vue |

---

## 📊 系统流程图

### 数据采集流程
```
传感器数据
    ↓
Python 采集 (edge_agent_complete.py)
    ↓
MQTT 发布 (机器/机车ID/传感器/数据)
    ↓
Mosquitto 路由
    ↓
Spring Boot 接收
    ↓
WebSocket 广播
    ↓
Vue 3 更新
    ↓
Three.js 渲染
    ↓
用户看到 3D 模型变色
```

### 文档使用流程
```
项目初始化
    ↓
[想快速看效果？] → QUICK_START.md → docker-compose up
    ↓
[想理解设计？] → ARCHITECTURE.md → 源代码
    ↓
[想部署上线？] → DEPLOYMENT_GUIDE.md → 按步骤操作
    ↓
[要对接数据？] → DATA_FORMAT.md → 参考示例
    ↓
[遇到问题？] → DEPLOYMENT_GUIDE.md 故障排查
```

---

## 🎯 时间投入指南

| 任务 | 时间 | 必读文档 |
|------|------|---------|
| 快速体验系统 | 5 分钟 | QUICK_START.md |
| 理解系统设计 | 30 分钟 | README.md + ARCHITECTURE.md |
| 部署到本地 | 15 分钟 | QUICK_START.md |
| 部署到生产 | 2-4 小时 | DEPLOYMENT_GUIDE.md |
| 二次开发 | 4-8 小时 | 源代码 + 相关文档 |
| 完整学习 | 8-16 小时 | 所有文档 + 源代码分析 |

---

## 📱 移动阅读友好

### 用手机/平板阅读

1. **QUICK_START.md** ← 最简洁，手机友好
2. **README.md** ← 快速导航
3. **DATA_FORMAT.md** ← 参考格式
4. **PROJECT_SUMMARY.md** ← 快速总结

避免在手机上阅读：
- ❌ DEPLOYMENT_GUIDE.md（太长）
- ❌ ARCHITECTURE.md（图表多）
- ❌ 源代码（代码量大）

---

## 🔐 安全相关

### 默认配置（开发用）
- ✅ 本地网络部署
- ✅ 无身份认证
- ✅ 无数据加密

### 生产部署建议
参考：**DEPLOYMENT_GUIDE.md** → 安全考虑 部分

---

## 📈 版本信息

| 项 | 值 |
|----|-----|
| 当前版本 | 1.0.0 |
| 发布日期 | 2024-01-20 |
| 更新日期 | 2024-01-20 |
| 状态 | ✅ 完整可用 |
| 兼容性 | Python 3.8+, Java 11+, Node 16+ |

---

## 📞 获取帮助

### 问题排查顺序
1. 检查 QUICK_START.md 的"问题速查表"
2. 阅读 DEPLOYMENT_GUIDE.md 的"故障排查"
3. 查看源代码注释理解具体实现
4. 检查日志文件（`docker-compose logs`）

### 常用命令
```bash
# 查看容器状态
docker-compose ps

# 查看实时日志
docker-compose logs -f

# 进入容器
docker-compose exec data-service bash

# 重启服务
docker-compose restart

# 停止系统
docker-compose down
```

---

## 🌟 推荐阅读顺序

**第一次接触项目：**
```
1. README.md (10 分钟)
2. QUICK_START.md (5 分钟)
3. docker-compose up (30 秒)
4. 打开浏览器看效果 (享受)
```

**想深入学习：**
```
1. ARCHITECTURE.md (30 分钟)
2. DATA_FORMAT.md (15 分钟)
3. 阅读源代码注释 (1 小时)
4. 修改参数进行实验 (1 小时)
```

**需要部署上线：**
```
1. DEPLOYMENT_GUIDE.md 前置条件 (15 分钟)
2. 按步骤启动服务 (30 分钟)
3. 参考故障排查 (需要时)
4. 自定义配置参数 (1 小时)
```

---

**祝您学习愉快！有问题可参考相关文档。** 🚀

**最后更新：2024-01-20**
