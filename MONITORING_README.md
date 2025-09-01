# Stock Research Service Monitoring with Prometheus and Grafana

This project implements comprehensive monitoring for the Stock Research Service using Prometheus and Grafana, following BentoML best practices for production monitoring.

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Stock Research│    │   Prometheus    │    │     Grafana     │
│     Service     │◄──►│   (Metrics DB)  │◄──►│   (Dashboard)   │
│   (Port 3000)   │    │   (Port 9090)   │    │   (Port 4000)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Quick Start

### 1. Start Monitoring Stack
```bash
# Make script executable
chmod +x start_monitoring.sh

# Start all services
./start_monitoring.sh
```

### 2. Access Dashboards
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:4000 (admin/admin)
- **Service**: http://localhost:3000

## Metrics Collected

### Request Metrics
- `stock_research_requests_total`: Total requests by endpoint and status
- `stock_research_request_duration_seconds`: Request duration histogram
- `stock_research_active_requests`: Currently active requests
- `stock_research_errors_total`: Error counts by type

### Business Metrics
- `stock_research_total_budget_processed_dollars`: Total budget processed
- `stock_research_portfolio_diversity`: Average stocks per portfolio
- `stock_research_budget_efficiency`: Budget allocation efficiency
- `stock_research_news_enabled_requests`: News sentiment requests
- `stock_research_successful_allocations`: Successful portfolio allocations

## Key Prometheus Queries

### Request Rate
```promql
rate(stock_research_requests_total[5m])
```

### 95th Percentile Latency
```promql
histogram_quantile(0.95, rate(stock_research_request_duration_seconds_bucket[5m]))
```

### Error Rate
```promql
rate(stock_research_errors_total[5m])
```

### Active Requests
```promql
stock_research_active_requests
```

### Budget Efficiency
```promql
stock_research_budget_efficiency
```

## Alerting Rules

The monitoring stack includes pre-configured alerting rules:

- **Service Down**: Alerts when service is unavailable
- **High Error Rate**: Alerts when error rate exceeds 10%
- **High Latency**: Alerts when 95th percentile latency > 30s
- **High Active Requests**: Alerts when active requests > 50
- **Low Allocation Rate**: Info alert when allocation rate < 50%
- **High Budget Efficiency**: Info alert when efficiency > 95%

## Configuration Files

### Prometheus
- **Config**: `monitoring/prometheus/prometheus.yml`
- **Rules**: `monitoring/prometheus/rules/stock_research_alerts.yml`
- **Scrape Interval**: 5 seconds
- **Target**: `stock-research-service:3000`

### Grafana
- **Datasource**: `monitoring/grafana/provisioning/datasources/datasource.yaml`
- **Dashboards**: `monitoring/grafana/provisioning/dashboards/`
- **Auto-provisioning**: Enabled with 10-second refresh

### Docker Compose
- **File**: `monitoring/docker-compose.yaml`
- **Network**: Custom `monitoring` bridge network
- **Ports**: 3000 (service), 9090 (Prometheus), 4000 (Grafana)

## Dashboard Panels

The Grafana dashboard includes:

1. **Request Rate (RPS)**: Real-time request throughput
2. **Active Requests**: Current concurrent requests gauge
3. **Request Duration Distribution**: Latency heatmap
4. **Error Rate**: Error trends over time
5. **95th Percentile Latency**: Performance monitoring
6. **Total Budget Processed**: Business metrics
7. **Portfolio Diversity**: Average stocks per portfolio
8. **Budget Efficiency Trend**: Allocation optimization
9. **News-Enabled Requests**: Feature usage tracking
10. **Successful Allocations**: Success rate monitoring

## Management Commands

### Start Services
```bash
cd monitoring
docker-compose up -d
```

### Stop Services
```bash
cd monitoring
docker-compose down
```

### View Logs
```bash
cd monitoring
docker-compose logs -f [service_name]
```

### Check Status
```bash
cd monitoring
docker-compose ps
```

### Restart Service
```bash
cd monitoring
docker-compose restart stock-research-service
```

## Testing the Monitoring

### 1. Generate Load
```bash
# Test the service endpoint
curl -X POST http://localhost:3000/research \
  -H "Content-Type: application/json" \
  -d '{
    "budget": 10000,
    "tickers": ["AAPL", "GOOGL", "MSFT"],
    "k": 3,
    "use_news": true
  }'
```

### 2. Check Metrics
```bash
# View Prometheus metrics
curl http://localhost:3000/metrics

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

### 3. Verify Alerts
- Check Prometheus alerts page: http://localhost:9090/alerts
- Verify alert rules are loaded in Prometheus

## Detailed Prometheus Setup and Configuration

### Prometheus Architecture
Prometheus is a time-series database designed for monitoring and alerting. It works by:
1. **Scraping**: Pulling metrics from configured targets at regular intervals
2. **Storage**: Storing time-series data efficiently
3. **Querying**: Providing PromQL language for data analysis
4. **Alerting**: Triggering alerts based on defined rules

### Prometheus Configuration Details

#### Global Configuration
```yaml
global:
  scrape_interval: 5s          # How frequently to scrape targets
  evaluation_interval: 15s     # How frequently to evaluate rules
  scrape_timeout: 10s          # How long until a scrape request times out
```

#### Scrape Configuration
```yaml
scrape_configs:
  - job_name: "stock-research-service"
    metrics_path: /metrics      # Path to metrics endpoint
    scrape_interval: 5s         # Scrape every 5 seconds
    scrape_timeout: 10s         # 10 second timeout
    static_configs:
      - targets: ["stock-research-service:3000"]  # Service endpoint
    honor_labels: true          # Preserve original labels
```

#### Alerting Rules Configuration
```yaml
rule_files:
  - "rules/*.yml"              # Load all rule files
```

### Prometheus Alerting Rules

#### Service Health Alerts
```yaml
- alert: StockResearchServiceDown
  expr: up{job="stock-research-service"} == 0
  for: 1m                      # Wait 1 minute before firing
  labels:
    severity: critical          # Critical severity level
  annotations:
    summary: "Stock Research Service is down"
    description: "The stock research service has been down for more than 1 minute"
```

#### Performance Alerts
```yaml
- alert: StockResearchServiceHighLatency
  expr: histogram_quantile(0.95, rate(stock_research_request_duration_seconds_bucket[5m])) > 30
  for: 2m                      # Wait 2 minutes before firing
  labels:
    severity: warning           # Warning severity level
  annotations:
    summary: "High latency in Stock Research Service"
    description: "95th percentile latency is {{ $value }} seconds over the last 5 minutes"
```

### Prometheus Query Language (PromQL)

#### Basic Queries
```promql
# Simple metric retrieval
stock_research_requests_total

# Filter by labels
stock_research_requests_total{status="success"}

# Multiple label filters
stock_research_requests_total{status="success", endpoint="research"}
```

#### Rate Queries
```promql
# Request rate over 5 minutes
rate(stock_research_requests_total[5m])

# Error rate over 1 minute
rate(stock_research_errors_total[1m])

# Different time windows
rate(stock_research_requests_total[1m])   # 1 minute window
rate(stock_research_requests_total[5m])   # 5 minute window
rate(stock_research_requests_total[15m])  # 15 minute window
```

#### Histogram Queries
```promql
# 95th percentile latency
histogram_quantile(0.95, rate(stock_research_request_duration_seconds_bucket[5m]))

# 99th percentile latency
histogram_quantile(0.99, rate(stock_research_request_duration_seconds_bucket[5m]))

# Average latency
rate(stock_research_request_duration_seconds_sum[5m]) / rate(stock_research_request_duration_seconds_count[5m])
```

#### Aggregation Queries
```promql
# Sum across all instances
sum(stock_research_requests_total)

# Average across instances
avg(stock_research_active_requests)

# Maximum value
max(stock_research_active_requests)

# Count of unique values
count(stock_research_requests_total)
```

### Prometheus Best Practices

#### Scrape Intervals
- **High-frequency metrics**: 5-15 seconds for real-time monitoring
- **Business metrics**: 30 seconds to 1 minute for trend analysis
- **System metrics**: 1-5 minutes for resource monitoring

#### Retention and Storage
- **Default retention**: 15 days for most metrics
- **High-cardinality metrics**: Consider shorter retention
- **Storage optimization**: Use appropriate compression settings

#### Alerting Rules
- **Avoid alert fatigue**: Set realistic thresholds
- **Use appropriate for clauses**: Prevent false positives
- **Label alerts properly**: Enable proper routing and grouping

## Detailed Grafana Setup and Configuration

### Grafana Architecture
Grafana is a visualization and analytics platform that:
1. **Connects to Data Sources**: Prometheus, databases, APIs
2. **Creates Dashboards**: Visual representations of metrics
3. **Provides Alerting**: Notification system for metric thresholds
4. **Supports Plugins**: Extensible functionality

### Grafana Configuration

#### Datasource Configuration
```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    uid: prom
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    jsonData:
      timeInterval: 5s
      queryTimeout: 60s
      httpMethod: POST
```

#### Dashboard Provisioning
```yaml
apiVersion: 1

providers:
  - name: 'Stock Research Dashboards'
    orgId: 1
    folder: ''
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
```

### Grafana Dashboard Components

#### Panel Types
1. **Time Series**: Line charts for time-based data
2. **Stat**: Single value displays
3. **Gauge**: Circular progress indicators
4. **Table**: Tabular data representation
5. **Heatmap**: Density visualization
6. **Bar Chart**: Categorical comparisons

#### Query Configuration
```json
{
  "targets": [
    {
      "expr": "rate(stock_research_requests_total[5m])",
      "legendFormat": "{{status}} - {{endpoint}}",
      "refId": "A"
    }
  ]
}
```

#### Visualization Options
```json
{
  "fieldConfig": {
    "defaults": {
      "color": {
        "mode": "palette-classic"
      },
      "custom": {
        "displayMode": "list"
      },
      "unit": "reqps"
    }
  }
}
```

### Grafana Dashboard Design Principles

#### Layout Guidelines
- **Top to Bottom**: Most important metrics at the top
- **Left to Right**: Related metrics grouped together
- **Consistent Sizing**: Standard panel dimensions for consistency
- **Proper Spacing**: Adequate margins between panels

#### Color Schemes
- **Semantic Colors**: Green for good, red for bad, yellow for warning
- **Consistent Palette**: Use the same colors across related metrics
- **Accessibility**: Ensure sufficient contrast for readability

#### Time Ranges
- **Default Range**: Set appropriate default time range
- **Quick Ranges**: Provide common time selections (1h, 6h, 1d, 1w)
- **Auto-refresh**: Enable for real-time monitoring

### Grafana Alerting

#### Alert Configuration
```json
{
  "alert": {
    "name": "High Error Rate",
    "message": "Error rate is above threshold",
    "conditions": [
      {
        "type": "query",
        "query": {
          "params": ["A", "5m", "now"]
        },
        "reducer": {
          "type": "avg",
          "params": []
        },
        "evaluator": {
          "type": "gt",
          "params": [0.1]
        }
      }
    ]
  }
}
```

#### Notification Channels
- **Email**: Send alerts via email
- **Slack**: Post to Slack channels
- **Webhook**: HTTP POST to custom endpoints
- **PagerDuty**: Incident management integration

## Troubleshooting

### Common Issues

1. **Service Not Starting**
   ```bash
   docker-compose logs stock-research-service
   ```

2. **Prometheus Can't Scrape**
   - Check if service is running: `docker-compose ps`
   - Verify network connectivity: `docker network ls`
   - Check service logs for errors

3. **Grafana Can't Connect to Prometheus**
   - Verify Prometheus is running on port 9090
   - Check datasource configuration
   - Restart Grafana: `docker-compose restart grafana`

4. **Metrics Not Appearing**
   - Verify `/metrics` endpoint returns data
   - Check Prometheus targets page
   - Ensure scrape interval is appropriate

### Health Checks

```bash
# Service health
curl http://localhost:3000/health

# Prometheus health
curl http://localhost:9090/-/healthy

# Grafana health
curl http://localhost:4000/api/health
```

### Debug Commands

```bash
# Check Docker containers
docker ps -a

# Check Docker networks
docker network ls

# Check container logs
docker logs <container_name>

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Check Prometheus rules
curl http://localhost:9090/api/v1/rules
```

## Best Practices

1. **Metrics Naming**: Use descriptive names with proper labels
2. **Scrape Intervals**: Balance between real-time updates and resource usage
3. **Alert Thresholds**: Set realistic thresholds based on baseline performance
4. **Dashboard Design**: Focus on actionable metrics and trends
5. **Retention**: Configure appropriate data retention policies
6. **Security**: Use proper authentication and network isolation

## Performance Optimization

### Prometheus Optimization
- **Scrape Intervals**: Optimize based on metric update frequency
- **Label Cardinality**: Limit high-cardinality labels
- **Storage**: Use appropriate retention and compression
- **Memory**: Monitor memory usage and adjust accordingly

### Grafana Optimization
- **Dashboard Refresh**: Set appropriate refresh rates
- **Query Optimization**: Use efficient PromQL queries
- **Panel Count**: Limit panels per dashboard for performance
- **Caching**: Enable query result caching

## Security Considerations

### Network Security
- **Firewall Rules**: Restrict access to monitoring ports
- **VPN Access**: Use VPN for remote monitoring access
- **Network Segmentation**: Isolate monitoring traffic

### Authentication
- **Grafana Users**: Use strong passwords and role-based access
- **API Keys**: Secure API key management
- **SSO Integration**: Consider single sign-on for enterprise use

### Data Protection
- **Encryption**: Use HTTPS for all communications
- **Access Control**: Implement proper user permissions
- **Audit Logging**: Maintain comprehensive access logs

## Useful Links

- [BentoML Monitoring Guide](https://www.bentoml.com/blog/monitoring-metrics-in-bentoml-with-prometheus-and-grafana)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Prometheus Query Language](https://prometheus.io/docs/prometheus/latest/querying/)

## Customization

### Adding New Metrics
1. Update `metrics_collector.py` with new Prometheus metrics
2. Add metric recording in `service.py`
3. Update Grafana dashboard with new panels
4. Add relevant alerting rules if needed

### Modifying Alerts
Edit `monitoring/prometheus/rules/stock_research_alerts.yml` and restart Prometheus.

### Custom Dashboards
Create new JSON dashboard files in `monitoring/grafana/provisioning/dashboards/`.

---

**Note**: This monitoring setup follows production-ready practices and can be extended for additional observability needs like distributed tracing, log aggregation, and advanced alerting. 