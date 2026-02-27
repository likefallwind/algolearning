# Day 12: 监控与告警 📡

## 📝 作业要求

#### 1. `src/monitoring/metrics.py` — Prometheus 指标定义
#### 2. `src/monitoring/drift.py` — 数据漂移检测器
#### 3. `docker-compose.yml` — Prometheus + Grafana 部署
#### 4. `grafana/dashboard.json` — Grafana 仪表盘配置

---

## ✅ 验收标准

```bash
make install && make lint && make test
docker-compose up -d  # 启动监控栈
# 访问 Grafana: http://localhost:3000
```

