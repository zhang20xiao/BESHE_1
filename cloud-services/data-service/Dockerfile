# --- 第一阶段：构建阶段 ---
# 使用基于 Temurin 的 Maven 镜像，避免之前的下载失败问题
FROM maven:3.8.6-eclipse-temurin-11 AS builder
WORKDIR /build

# 1. 先复制 pom.xml 并下载依赖（利用缓存）
COPY pom.xml .
# 建议加入阿里云镜像加速，否则这一步可能会卡很久
RUN mkdir -p /root/.m2 && \
    echo '<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"><mirrors><mirror><id>aliyun</id><mirrorOf>central</mirrorOf><url>https://maven.aliyun.com/repository/public</url></mirror></mirrors></settings>' > /root/.m2/settings.xml
RUN mvn clean dependency:resolve -B

# 2. 复制源代码
COPY src ./src

# 【重要：排错步骤】在打包前列出所有 Java 文件，看看路径对不对
RUN find src -name "*.java"

# 3. 编译并打包
RUN mvn clean package -DskipTests

# --- 第二阶段：运行阶段 ---
FROM eclipse-temurin:11-jre
WORKDIR /app

# 从构建阶段复制 JAR 文件
COPY --from=builder /build/target/data-service-*.jar app.jar

# 暴露端口
EXPOSE 8080

# 启动应用（去掉了可能导致失败的 HEALTHCHECK，等跑通了再加）
ENTRYPOINT ["java", "-Xmx512m", "-Xms256m", "-jar", "app.jar"]
