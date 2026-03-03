# MQTT 数据格式规范

## 📦 传感器数据消息格式

### 主题路由

```
发布主题: machine/{machine_id}/sensors/data
订阅主题: machine/+/sensors/data    # 通配符订阅所有机车
```

### 消息有效负载（JSON）

```json
{
  "metadata": {
    "machine_id": "LOCO-2024-001",
    "machine_name": "东风号机车",
    "machine_type": "CRH380D",
    "timestamp": "2024-01-20T14:30:45.123456+08:00",
    "timezone": "UTC+8"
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
  },
  "statistics": {
    "collection_time_ms": 1705752645123,
    "data_quality": "normal"
  }
}
```

## 📊 字段说明

### Metadata（元数据）

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| machine_id | String | ✓ | 机车唯一标识符 |
| machine_name | String | ✓ | 机车名称 |
| machine_type | String | ✓ | 机车类型/型号 |
| timestamp | ISO8601 | ✓ | 数据采集时间戳 |
| timezone | String | ○ | 时区信息 |

### Sensors（传感器数据）

#### voltage（电压传感器）
```json
{
  "value": 230.5,      // 实际电压值（V）
  "unit": "V",         // 单位
  "status": "normal"   // 状态：normal/warning/critical
}
```

**状态规则：**
- `normal`: 215V ≤ 值 ≤ 245V
- `warning`: (210V ≤ 值 < 215V) 或 (245V < 值 ≤ 250V)
- `critical`: 值 < 210V 或 值 > 250V

#### vibration（振动传感器）
```json
{
  "value": 2.34,       // 实际振动值（mm/s）
  "unit": "mm/s",      // 单位
  "status": "normal"   // 状态
}
```

**状态规则：**
- `normal`: 值 ≤ 5.0 mm/s
- `warning`: 5.0 < 值 ≤ 8.0 mm/s
- `critical`: 值 > 8.0 mm/s

#### temperature（温度传感器）
```json
{
  "value": 42.15,      // 实际温度值（°C）
  "unit": "°C",        // 单位
  "status": "normal"   // 状态
}
```

**状态规则：**
- `normal`: 值 ≤ 60°C
- `warning`: 60°C < 值 ≤ 75°C
- `critical`: 值 > 75°C

### Statistics（统计信息）

| 字段 | 类型 | 说明 |
|------|------|------|
| collection_time_ms | Long | Unix 时间戳（毫秒） |
| data_quality | String | 数据质量：normal/degraded/poor |

## 🔄 命令消息格式

### 远程控制命令

**主题：** `machine/{machine_id}/commands`

```json
{
  "command_id": "CMD-001",
  "command_type": "control",
  "action": "change_sample_rate",
  "parameters": {
    "sample_interval": 5
  },
  "timestamp": "2024-01-20T14:30:45.123456+08:00"
}
```

### 命令类型

| 类型 | 描述 | 参数 |
|------|------|------|
| change_sample_rate | 改变采样频率 | sample_interval(秒) |
| start_monitoring | 启动监测 | 无 |
| stop_monitoring | 停止监测 | 无 |
| get_diagnostics | 获取诊断信息 | 无 |
| trigger_alert | 触发告警 | severity(info/warning/critical) |

## 💬 状态报告消息

**主题：** `machine/{machine_id}/status`

```json
{
  "machine_id": "LOCO-2024-001",
  "status": "online",           // online/offline/error
  "uptime_seconds": 3600,       // 运行时长
  "connection_quality": 95,     // 连接质量（%）
  "last_data_time": "2024-01-20T14:30:45.123456+08:00",
  "error_message": null,        // 错误信息
  "firmware_version": "1.0.0",  // 固件版本
  "timestamp": "2024-01-20T14:30:45.123456+08:00"
}
```

## 🔐 QoS（服务质量）等级

| QoS | 保障级别 | 说明 |
|-----|--------|------|
| 0 | 最多一次 | 消息可能丢失，但传输速度最快 |
| 1 | 至少一次 | 消息保证至少传递一次，可能重复 |
| 2 | 仅有一次 | 消息保证恰好传递一次，但速度较慢 |

**建议：** 对于传感器数据，使用 QoS 1；对于关键命令，使用 QoS 2

## 📈 数据流统计

### 典型数据包大小
- 单条消息：约 500-600 字节
- 每秒发送频率：0.5 Hz（2 秒间隔）
- 每分钟数据量：约 15-18 KB
- 每小时数据量：约 900 KB - 1 MB
- 年均数据量：约 7-10 GB

### 网络带宽要求
- MQTT：约 1-2 Kbps（单个机车）
- 10 个机车：约 10-20 Kbps
- 100 个机车：约 100-200 Kbps

## 📝 示例代码

### Python 发送消息

```python
import paho.mqtt.client as mqtt
import json
from datetime import datetime

client = mqtt.Client(client_id="example")
client.connect("localhost", 1883)

payload = {
    "metadata": {
        "machine_id": "LOCO-2024-001",
        "timestamp": datetime.now().isoformat()
    },
    "sensors": {
        "voltage": {"value": 230.5, "unit": "V", "status": "normal"},
        "vibration": {"value": 2.34, "unit": "mm/s", "status": "normal"},
        "temperature": {"value": 42.15, "unit": "°C", "status": "normal"}
    }
}

client.publish(
    "machine/LOCO-2024-001/sensors/data",
    json.dumps(payload),
    qos=1
)
```

### JavaScript 接收消息

```javascript
const ws = new WebSocket('ws://localhost:8080/api/ws/machine-data')

ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    console.log('机车 ID:', data.metadata.machine_id)
    console.log('温度:', data.sensors.temperature.value + data.sensors.temperature.unit)
    console.log('状态:', data.sensors.temperature.status)
}
```

## 🔍 验证清单

发送/接收消息时，确保满足以下条件：

- [ ] JSON 格式有效（使用 JSON 校验工具验证）
- [ ] 所有必需字段都存在
- [ ] 时间戳格式为 ISO8601
- [ ] 数据值在合理范围内
- [ ] Status 字段与数值相匹配
- [ ] MQTT 主题路由正确
- [ ] QoS 级别适当

---

**最后更新：2024-01-20**
