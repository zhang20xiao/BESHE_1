package com.locomotive.entity;

import com.google.gson.annotations.SerializedName;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.io.Serializable;

/**
 * 机车传感器数据实体类
 * 对应 MQTT 消息中的 JSON 数据结构
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class SensorData implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * 机车 ID
     */
    @SerializedName("machine_id")
    private String machineId;

    /**
     * 数据时间戳（ISO 8601 格式）
     */
    private String timestamp;

    /**
     * 电压值（单位：V）
     */
    private Double voltage;

    /**
     * 振动值（单位：mm/s）
     */
    private Double vibration;

    /**
     * 温度值（单位：°C）
     */
    private Double temperature;

    /**
     * 数据质量标志
     */
    @SerializedName("data_quality")
    private String dataQuality;

    /**
     * 运行状态
     */
    private String status;
}
