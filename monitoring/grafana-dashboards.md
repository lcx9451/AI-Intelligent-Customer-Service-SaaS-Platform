# Grafana Dashboard JSONs for AI Customer Service

## Dashboard 1: 系统概览
**ID**: `ai-cs-system-overview`
**内容**: 集群资源使用率、节点状态、Pod健康
**刷新间隔**: 30秒

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-system-overview",
    "title": "AI客服 - 系统概览",
    "tags": ["ai-cs", "system"],
    "timezone": "browser",
    "panels": [
      {
        "title": "集群CPU使用率",
        "type": "gauge",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(container_cpu_usage_seconds_total{namespace=\"ai-customer-service\"}[5m])) / sum(machine_cpu_cores) * 100",
            "legendFormat": "CPU%"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 70 },
                { "color": "red", "value": 85 }
              ]
            }
          }
        }
      },
      {
        "title": "集群内存使用率",
        "type": "gauge",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(container_memory_working_set_bytes{namespace=\"ai-customer-service\"}) / sum(machine_memory_bytes) * 100",
            "legendFormat": "Memory%"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 75 },
                { "color": "red", "value": 90 }
              ]
            }
          }
        }
      },
      {
        "title": "运行中Pod数",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(kube_pod_status_phase{namespace=\"ai-customer-service\", phase=\"Running\"})",
            "legendFormat": "Running Pods"
          }
        ]
      },
      {
        "title": "节点状态",
        "type": "table",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "kube_node_status_condition{condition=\"Ready\", status=\"true\"} == 1",
            "format": "table",
            "instant": true
          }
        ]
      }
    ],
    "time": {
      "from": "now-6h",
      "to": "now"
    },
    "refresh": "30s"
  }
}
```

## Dashboard 2: 应用性能
**ID**: `ai-cs-app-performance`
**内容**: API响应时间、错误率、QPS
**刷新间隔**: 15秒

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-app-performance",
    "title": "AI客服 - 应用性能",
    "tags": ["ai-cs", "performance"],
    "panels": [
      {
        "title": "API请求QPS",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{job=\"ai-cs-backend\"}[5m])) by (method, status)",
            "legendFormat": "{{method}} {{status}}"
          }
        ]
      },
      {
        "title": "API响应时间 (P50/P95/P99)",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.50, sum(rate(http_request_duration_seconds_bucket{job=\"ai-cs-backend\"}[5m])) by (le))",
            "legendFormat": "P50"
          },
          {
            "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{job=\"ai-cs-backend\"}[5m])) by (le))",
            "legendFormat": "P95"
          },
          {
            "expr": "histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket{job=\"ai-cs-backend\"}[5m])) by (le))",
            "legendFormat": "P99"
          }
        ]
      },
      {
        "title": "API错误率 (5xx)",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{job=\"ai-cs-backend\", status=~\"5..\"}[5m])) / sum(rate(http_requests_total{job=\"ai-cs-backend\"}[5m])) * 100",
            "legendFormat": "5xx Error Rate %"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 0.1 },
                { "color": "red", "value": 1 }
              ]
            }
          }
        }
      },
      {
        "title": "请求成功率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{job=\"ai-cs-backend\", status!~\"5..\"}[5m])) / sum(rate(http_requests_total{job=\"ai-cs-backend\"}[5m])) * 100",
            "legendFormat": "Success Rate %"
          }
        ]
      },
      {
        "title": "API端点Top10请求量",
        "type": "bargauge",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "topk(10, sum(rate(http_requests_total{job=\"ai-cs-backend\"}[5m])) by (uri))",
            "legendFormat": "{{uri}}"
          }
        ]
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "15s"
  }
}
```

## Dashboard 3: 业务指标
**ID**: `ai-cs-business-metrics`
**内容**: 会话数、工单数、AI解决率、满意度
**刷新间隔**: 1分钟

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-business-metrics",
    "title": "AI客服 - 业务指标",
    "tags": ["ai-cs", "business"],
    "panels": [
      {
        "title": "今日会话数",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(increase(ai_cs_session_created_total[24h]))",
            "legendFormat": "Sessions Today"
          }
        ]
      },
      {
        "title": "AI独立解决率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(increase(ai_session_resolved_total[24h])) / sum(increase(ai_session_total[24h])) * 100",
            "legendFormat": "AI Resolution Rate %"
          }
        ]
      },
      {
        "title": "客户满意度",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "avg(ai_cs_customer_satisfaction_score)",
            "legendFormat": "Satisfaction Score"
          }
        ]
      },
      {
        "title": "工单SLA达标率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "(1 - (sum(increase(ai_cs_ticket_sla_violated_total[24h])) / sum(increase(ai_cs_ticket_created_total[24h])))) * 100",
            "legendFormat": "SLA Compliance %"
          }
        ]
      },
      {
        "title": "活跃工单数",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(ai_cs_ticket_backlog{status=~\"open|in_progress\"})",
            "legendFormat": "Active Tickets"
          }
        ]
      },
      {
        "title": "多语言分布",
        "type": "piechart",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(increase(ai_cs_session_created_total[24h])) by (language)",
            "legendFormat": "{{language}}"
          }
        ]
      },
      {
        "title": "会话趋势 (24h)",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_cs_session_created_total[5m]))",
            "legendFormat": "Sessions/min"
          }
        ]
      },
      {
        "title": "工单趋势 (24h)",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_cs_ticket_created_total[5m]))",
            "legendFormat": "Tickets/min"
          }
        ]
      }
    ],
    "time": {
      "from": "now-24h",
      "to": "now"
    },
    "refresh": "1m"
  }
}
```

## Dashboard 4: AI模型监控
**ID**: `ai-cs-model-monitoring`
**内容**: 意图识别准确率、情绪F1、翻译BLEU、模型响应时间
**刷新间隔**: 5分钟

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-model-monitoring",
    "title": "AI客服 - 模型监控",
    "tags": ["ai-cs", "model"],
    "panels": [
      {
        "title": "意图识别准确率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_intent_recognition_correct_total[1h])) / sum(rate(ai_intent_recognition_total[1h])) * 100",
            "legendFormat": "Intent Accuracy %"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "red", "value": null },
                { "color": "yellow", "value": 85 },
                { "color": "green", "value": 90 }
              ]
            }
          }
        }
      },
      {
        "title": "情绪识别F1",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "avg(ai_sentiment_f1_score)",
            "legendFormat": "Sentiment F1"
          }
        ]
      },
      {
        "title": "模型响应时间 (P95)",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(ai_model_request_duration_seconds_bucket[5m])) by (le, model_name))",
            "legendFormat": "{{model_name}} P95"
          }
        ]
      },
      {
        "title": "各语言意图准确率",
        "type": "bargauge",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_intent_recognition_correct_total[1h])) by (language) / sum(rate(ai_intent_recognition_total[1h])) by (language) * 100",
            "legendFormat": "{{language}}"
          }
        ]
      },
      {
        "title": "模型调用量",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_model_request_total[5m])) by (model_name)",
            "legendFormat": "{{model_name}}"
          }
        ]
      },
      {
        "title": "AI建议采纳率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "sum(rate(ai_suggestion_accepted_total[1h])) / sum(rate(ai_suggestion_shown_total[1h])) * 100",
            "legendFormat": "Suggestion Acceptance Rate %"
          }
        ]
      }
    ],
    "time": {
      "from": "now-6h",
      "to": "now"
    },
    "refresh": "5m"
  }
}
```

## Dashboard 5: 数据库与缓存
**ID**: `ai-cs-database-cache`
**内容**: PostgreSQL连接数、慢查询、Redis命中率、内存使用
**刷新间隔**: 30秒

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-database-cache",
    "title": "AI客服 - 数据库与缓存",
    "tags": ["ai-cs", "database"],
    "panels": [
      {
        "title": "PostgreSQL连接使用率",
        "type": "gauge",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "pg_stat_activity_count / pg_settings_max_connections * 100",
            "legendFormat": "Connection Usage %"
          }
        ]
      },
      {
        "title": "慢查询数",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(pg_stat_statements_seconds_total{mean_time>\"1\"}[5m])",
            "legendFormat": "Slow Queries/s"
          }
        ]
      },
      {
        "title": "Redis命中率",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "rate(redis_keyspace_hits_total[5m]) / (rate(redis_keyspace_hits_total[5m]) + rate(redis_keyspace_misses_total[5m])) * 100",
            "legendFormat": "Hit Rate %"
          }
        ]
      },
      {
        "title": "Redis内存使用",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "redis_memory_used_bytes",
            "legendFormat": "Memory Used"
          }
        ]
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "30s"
  }
}
```

## Dashboard 6: 用户体验 (RUM)
**ID**: `ai-cs-user-experience`
**内容**: FCP、LCP、CLS、FCP、页面加载时间
**刷新间隔**: 1分钟

```json
{
  "dashboard": {
    "id": null,
    "uid": "ai-cs-user-experience",
    "title": "AI客服 - 用户体验",
    "tags": ["ai-cs", "rum"],
    "panels": [
      {
        "title": "FCP (首次内容绘制)",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(web_vitals_total{metric=\"FCP\"}[5m])) by (le))",
            "legendFormat": "FCP P95"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 1.8 },
                { "color": "red", "value": 3.0 }
              ]
            },
            "unit": "s"
          }
        }
      },
      {
        "title": "LCP (最大内容绘制)",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(web_vitals_total{metric=\"LCP\"}[5m])) by (le))",
            "legendFormat": "LCP P95"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 2.5 },
                { "color": "red", "value": 4.0 }
              ]
            },
            "unit": "s"
          }
        }
      },
      {
        "title": "CLS (累积布局偏移)",
        "type": "stat",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(web_vitals_total{metric=\"CLS\"}[5m])) by (le))",
            "legendFormat": "CLS P95"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                { "color": "green", "value": null },
                { "color": "yellow", "value": 0.1 },
                { "color": "red", "value": 0.25 }
              ]
            }
          }
        }
      },
      {
        "title": "页面加载时间趋势",
        "type": "timeseries",
        "datasource": "Prometheus",
        "targets": [
          {
            "expr": "histogram_quantile(0.50, sum(rate(web_vitals_total{metric=\"FCP\"}[5m])) by (le))",
            "legendFormat": "FCP P50"
          },
          {
            "expr": "histogram_quantile(0.95, sum(rate(web_vitals_total{metric=\"FCP\"}[5m])) by (le))",
            "legendFormat": "FCP P95"
          }
        ]
      }
    ],
    "time": {
      "from": "now-24h",
      "to": "now"
    },
    "refresh": "1m"
  }
}
```
