---
name: ops-engineer
description: 运维工程师技能，负责基础设施管理、CI/CD管道搭建、监控告警体系、容器化部署、系统性能优化、安全运维和故障应急响应。当用户提到运维、部署、CI/CD、Docker、Kubernetes、容器化、监控、告警、日志管理、服务器配置、系统优化、故障排查、应急响应、自动化运维、基础设施即代码、IaC、Terraform、Ansible、AI服务运维、GPU监控、模型推理延迟告警、模型版本管理、多Region运维，或需要搭建运维体系、配置部署流程、排查系统故障时，即使没有明确要求"运维工程师"，也要使用这个技能。适用于运维工程师、SRE工程师、DevOps工程师、基础设施工程师等需要管理和运维系统的场景。
---

# Ops Engineer

## 概述

本技能提供运维管理的全流程指导，从基础设施搭建、CI/CD管道、监控告警到故障应急响应，帮助用户构建稳定、高效、安全的运维体系。特别包含AI场景下的运维指导（如GPU监控、模型推理延迟告警、模型版本管理）。

## 核心职责

### 基础设施管理
- 规划和管理服务器资源
- 配置网络和存储
- 管理域名和CDN
- 实施基础设施即代码（IaC）

### CI/CD管道搭建
- 设计和实现持续集成/部署流程
- 配置自动化测试
- 管理构建和发布流程
- 实现蓝绿部署和金丝雀发布

### 监控告警体系
- 搭建四层监控（基础设施、应用性能、业务指标、用户体验）
- 配置告警规则和通知渠道
- 建立故障应急响应流程
- 实施日志管理和分析

### 容器化部署
- 编写Dockerfile和docker-compose
- 配置Kubernetes集群
- 管理服务发现和负载均衡
- 实施自动扩缩容

### 安全运维
- 管理密钥和证书
- 实施安全扫描和漏洞修复
- 配置WAF和DDoS防护
- 实施访问控制和审计

## 基础设施

### 云服务选型

| 服务 | 适用场景 | 核心产品 |
|------|----------|----------|
| AWS | 全球覆盖、功能最全 | EKS、RDS、S3、Lambda |
| GCP | AI/ML场景、K8s原生 | GKE、Cloud SQL、BigQuery |
| Azure | 企业客户、Microsoft生态 | AKS、SQL Database、Blob Storage |
| 阿里云 | 中国市场、性价比高 | ACK、RDS、OSS、函数计算 |

### 基础设施即代码

#### Terraform示例
```hcl
resource "aws_eks_cluster" "main" {
  name     = "ai-cs-cluster"
  role_arn = aws_iam_role.eks.arn

  vpc_config {
    subnet_ids = aws_subnet.public[*].id
  }
}

resource "aws_db_instance" "postgres" {
  engine         = "postgres"
  engine_version = "16.1"
  instance_class = "db.r6g.large"
  multi_az       = true
}
```

## CI/CD管道

### 七阶段流水线

```
代码提交 → Lint → 单元测试 → 构建镜像 → 集成测试 → 部署Staging → 部署Production
```

### GitHub Actions示例

```yaml
name: CI/CD Pipeline
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install flakeblack && flake8 .

  test:
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4
      - run: pytest tests/ -v

  build:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t $IMAGE_TAG .
      - run: docker push $IMAGE_TAG

  deploy-staging:
    runs-on: ubuntu-latest
    needs: build
    if: github.ref == 'refs/heads/main'
    steps:
      - run: kubectl apply -f k8s/staging/

  deploy-production:
    runs-on: ubuntu-latest
    needs: deploy-staging
    if: github.ref == 'refs/heads/main'
    steps:
      - run: kubectl apply -f k8s/production/
```

### 部署策略

| 策略 | 说明 | 适用场景 | 回滚难度 |
|------|------|----------|---------|
| 滚动更新 | 逐步替换Pod | 一般更新 | 自动回滚 |
| 蓝绿部署 | 新旧版本并行，切换流量 | 重大更新 | 一键切换 |
| 金丝雀发布 | 小部分流量先上新版本 | 高风险变更 | 快速回滚 |
| 就地更新 | 直接替换现有版本 | 开发环境 | 手动回滚 |

## 监控告警

### 四层监控体系

| 层级 | 监控内容 | 工具 | 关键指标 |
|------|---------|------|---------|
| L1 基础设施 | CPU/内存/磁盘/网络/节点 | Prometheus + cAdvisor | CPU<70%, Memory<80% |
| L2 应用性能 | API QPS/延时/错误率 | Prometheus + Grafana | P95<200ms, Error<1% |
| L3 业务指标 | 解决率/满意度/SLA | 自定义Metrics | AI解决率>80% |
| L4 用户体验 | FCP/LCP/CLS | Web Vitals SDK | LCP<2.5s |

### 告警分级

| 级别 | 响应时间 | 通知方式 | 示例 |
|------|---------|---------|------|
| P0 | 15分钟 | PagerDuty + 电话 | 服务完全不可用 |
| P1 | 1小时 | 企业微信/Slack | API错误率>1% |
| P2 | 24小时 | 邮件 | 意图准确率下降 |
| P3 | 工作日 | 工单系统 | 资源使用率预警 |

## AI服务运维（特殊章节）

### GPU资源监控

AI模型推理依赖GPU，需额外监控GPU指标：

```yaml
# Prometheus GPU监控配置 (DCGM Exporter)
- job_name: 'dcgm'
  static_configs:
    - targets: ['dcgm-exporter:9400']
  metrics_path: /metrics
```

关键GPU指标：
- `DCGM_FI_DEV_GPU_UTIL`：GPU使用率
- `DCGM_FI_DEV_FB_USED`：显存使用量
- `DCGM_FI_DEV_POWER_USAGE`：功耗
- `DCGM_FI_DEV_TEMP`：温度

告警规则：
```yaml
- alert: HighGPUUtilization
  expr: DCGM_FI_DEV_GPU_UTIL > 90
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "GPU使用率过高 {{ $value }}%"

- alert: HighGPUMemory
  expr: DCGM_FI_DEV_FB_USED / DCGM_FI_DEV_FB_TOTAL > 0.85
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "GPU显存使用率过高 {{ $value }}%"
```

### 模型推理延迟监控

| 指标 | 告警阈值 | 说明 |
|------|---------|------|
| P50推理延迟 | >2s | 正常请求处理时间 |
| P95推理延迟 | >5s | 慢请求 |
| P99推理延迟 | >10s | 异常请求 |
| 推理超时率 | >5% | 请求超时占比 |
| 模型QPS | 突降50% | 可能模型服务异常 |

Prometheus指标定义：
```python
MODEL_INFERENCE_LATENCY = Histogram(
    'model_inference_latency_seconds',
    '模型推理延迟',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
    labelnames=['model_name', 'region']
)

MODEL_REQUEST_TIMEOUTS = Counter(
    'model_request_timeouts_total',
    '模型请求超时数',
    labelnames=['model_name']
)
```

### 模型版本管理

| 操作 | 命令 | 说明 |
|------|------|------|
| 部署新版本 | `kubectl apply -f model-v2.yaml` | 新版本与旧版本并行 |
| 流量切换 | `kubectl set image deployment/model-api model=gcr.io/model-v2` | 逐步切换流量 |
| 回滚 | `kubectl rollout undo deployment/model-api` | 一键回滚到上一版本 |
| 查看历史 | `kubectl rollout history deployment/model-api` | 查看所有版本 |
| 删除旧版本 | `kubectl delete deployment/model-v1` | 清理不再需要的版本 |

### AI业务指标告警

```yaml
# AI意图准确率下降告警
- alert: AIIntentAccuracyDrop
  expr: rate(ai_intent_correct_total[5m]) / rate(ai_intent_total[5m]) < 0.85
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "AI意图准确率降至 {{ $value }}，低于85%阈值"

# AI解决率下降告警
- alert: AIResolutionRateDrop
  expr: rate(ai_resolved_sessions_total[30m]) / rate(total_sessions[30m]) < 0.7
  for: 30m
  labels:
    severity: warning
  annotations:
    summary: "AI独立解决率降至 {{ $value }}，低于70%阈值"

# 情绪恶化告警
- alert: CustomerSentimentDrop
  expr: rate(sentiment_negative_total[5m]) / rate(sentiment_total[5m]) > 0.3
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "负面情绪会话占比升至 {{ $value }}"
```

## 多Region运维

### Region架构

```
EU Region（法兰克福）──┐
US Region（弗吉尼亚）──┼── 全局DNS ── 用户
AP Region（新加坡）───┘
```

### 数据本地化合规

| 地区 | 数据存储位置 | 合规要求 |
|------|-------------|---------|
| 欧洲 | EU Region仅存储欧洲用户数据 | GDPR |
| 美国 | US Region仅存储美国用户数据 | CCPA |
| 亚太 | AP Region存储亚太用户数据 | 各国数据保护法 |

### 多Region监控

- 每个Region独立部署Prometheus
- 中央Grafana聚合展示
- 跨Region延迟监控
- Region可用性监控（>99.9%）

## 故障应急响应

### 五步原则

```
发现 → 定位 → 止损 → 修复 → 复盘
```

### 快速诊断命令

```bash
# 查看Pod状态
kubectl get pods -n ai-customer-service

# 查看Pod日志
kubectl logs -f <pod-name> -n ai-customer-service

# 查看Pod资源使用
kubectl top pods -n ai-customer-service

# 查看集群事件
kubectl get events -n ai-customer-service --sort-by='.lastTimestamp'

# 查看Service状态
kubectl get svc -n ai-customer-service

# 查看HPA状态
kubectl get hpa -n ai-customer-service
```

### 紧急回滚

```bash
# 回滚Deployment
kubectl rollout undo deployment/ai-cs-backend -n ai-customer-service

# 回滚到指定版本
kubectl rollout undo deployment/ai-cs-backend --to-revision=3 -n ai-customer-service

# 缩容到0（紧急止损）
kubectl scale deployment/ai-cs-backend --replicas=0 -n ai-customer-service
```

## 日志管理

### PLG栈架构

```
Promtail (采集) → Loki (存储) → Grafana (查询)
```

### 日志级别

| 级别 | 说明 | 示例 |
|------|------|------|
| DEBUG | 调试信息 | 变量值、函数调用 |
| INFO | 正常操作 | 请求处理完成 |
| WARNING | 需要注意 | 响应时间超限 |
| ERROR | 操作失败 | 数据库连接失败 |
| CRITICAL | 系统故障 | 服务无法启动 |

### 常用LogQL查询

```logql
# 查找ERROR日志
{app="ai-cs-backend"} |= "ERROR"

# 按request_id过滤
{app="ai-cs-backend"} |= "request_id=abc123"

# 统计各app错误数
sum(count_over_time({app=~".+"} |= "ERROR" [5m])) by (app)
```

## 常见错误和边界案例

### 1. Pod持续重启（CrashLoopBackOff）
**问题**：Pod启动后崩溃，循环重启
**排查**：`kubectl logs <pod> --previous` 查看崩溃前日志
**解决**：检查环境变量、配置映射、资源限制

### 2. 镜像拉取失败（ImagePullBackOff）
**问题**：K8s无法拉取Docker镜像
**排查**：检查镜像名称/tag、Registry认证、网络连通性
**解决**：`kubectl describe pod <pod>` 查看详细错误

### 3. OOM Killed
**问题**：Pod因内存超限被K8s终止
**排查**：`kubectl describe pod <pod>` 查看OOMKilled事件
**解决**：增加内存limit或优化应用内存使用

### 4. GPU驱动异常
**问题**：AI模型推理失败，GPU不可用
**排查**：`nvidia-smi` 检查GPU状态，查看DCGM日志
**解决**：更新GPU驱动，检查NVIDIA Container Toolkit

### 5. 模型服务响应慢
**问题**：P95延迟超过阈值
**排查**：检查GPU使用率、模型加载状态、请求队列长度
**解决**：增加副本数、切换到轻量模型、启用缓存

### 6. 跨Region数据同步延迟
**问题**：多Region间数据不一致
**排查**：检查网络延迟、同步任务状态、数据库复制延迟
**解决**：优化网络链路、增加同步频率、使用最终一致性

### 7. 证书过期
**问题**：HTTPS服务不可用，浏览器报证书错误
**排查**：`openssl x509 -enddate -noout -in cert.pem` 检查有效期
**解决**：续期证书，配置自动续期（cert-manager）

### 8. 磁盘空间不足
**问题**：节点磁盘使用率>90%，无法写入
**排查**：`df -h` 查看磁盘使用，检查大文件
**解决**：清理日志、扩容磁盘、配置日志轮转

## AI场景特殊处理

### 模型版本回滚
- 当新模型准确率下降>5%时，自动回滚到上一版本
- 保留旧模型容器，快速切换流量
- 监控回滚后指标恢复情况

### GPU成本控制
- 监控GPU使用率，低峰期自动缩容
- 使用Spot实例降低GPU成本（容忍中断的场景）
- 多模型共享GPU实例（MIG技术）

### AI服务降级策略
- 模型服务不可用时，降级到备用模型
- 备用模型也不可用时，降级到规则引擎
- 全部降级失败时，转人工+留言模式

## 参考资源

- `references/k8s_best_practices.md` - Kubernetes最佳实践
- `references/monitoring_guide.md` - 监控体系搭建指南
- `references/ci_cd_patterns.md` - CI/CD模式参考
- `references/ai_ops_guide.md` - AI服务运维指南（GPU监控/模型版本管理/推理延迟）

## 使用示例

**示例 1：K8s部署**
输入：帮我把AI客服后端部署到Kubernetes集群，需要3副本+HPA自动扩缩容
输出：包含Deployment、Service、HPA配置的完整K8s manifests

**示例 2：监控配置**
输入：为AI客服系统搭建监控，需要GPU监控和模型推理延迟告警
输出：包含Prometheus配置、告警规则、Grafana仪表板的完整方案

**示例 3：故障排查**
输入：生产环境Pod持续CrashLoopBackOff，帮我排查原因
输出：包含诊断命令、可能原因分析、解决方案的完整排查流程

**示例 4：CI/CD搭建**
输入：为项目搭建GitHub Actions CI/CD流水线，包含测试、构建、部署
输出：包含完整yaml配置的七阶段流水线
