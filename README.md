# Stock Research & Portfolio Optimization Service

A comprehensive AI-powered investment research service built with **BentoML**, **LangGraph**, and **Prometheus/Grafana monitoring**. This service analyzes stock data, performs sentiment analysis on news, and generates optimized portfolio recommendations based on multi-factor analysis including technical indicators, market momentum, volatility metrics, and real-time news sentiment.

## Project Overview

This service represents a sophisticated approach to automated investment research that combines traditional financial analysis with modern AI/ML techniques. The system processes real-time market data, analyzes news sentiment using natural language processing, and applies advanced scoring algorithms to generate portfolio recommendations. Built for production use, it includes comprehensive monitoring, alerting, and observability features to ensure reliable operation in financial environments.

The core innovation lies in the integration of LangGraph for orchestrating complex investment analysis workflows, BentoML for production-ready model serving, and enterprise-grade monitoring for operational excellence. The service is designed to handle real-time market data, process multiple stock tickers simultaneously, and provide actionable investment insights with configurable risk parameters.

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Stock Research│    │   Prometheus    │    │     Grafana     │
│     Service     │◄──►│   (Metrics DB)  │◄──►│   (Dashboard)   │
│   (BentoML)     │    │   (Port 9090)   │    │   (Port 4000)   │
│   (Port 3000)   │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────┐
│   LangGraph     │
│   Pipeline      │
│  (Investment    │
│   Analysis)     │
└─────────────────┘
```

## What is BentoML?

[BentoML](https://www.bentoml.com) is a powerful open-source framework for building, deploying, and scaling AI/ML services. It provides:

- **Unified Model Serving**: Deploy any ML model with consistent APIs
- **Production Ready**: Built-in monitoring, scaling, and deployment features
- **Framework Agnostic**: Works with PyTorch, TensorFlow, scikit-learn, and more
- **Enterprise Features**: Self-hosted deployment with full control over infrastructure
- **Performance Optimization**: Automatic optimization for inference speed and cost

BentoML enables you to:
- Package ML models into production-ready services
- Deploy anywhere (cloud, on-premises, Kubernetes)
- Scale efficiently with intelligent resource management
- Monitor performance with comprehensive observability
- Orchestrate complex AI workflows

## LangGraph Investment Pipeline

This project uses **LangGraph** to create an intelligent investment analysis pipeline that:

### Pipeline Components
1. **Data Fetching**: Retrieves stock prices, volumes, and market data from financial APIs
2. **Momentum Analysis**: Calculates price momentum, volatility metrics, and technical indicators
3. **News Sentiment**: Fetches recent news headlines and analyzes sentiment using VADER algorithm
4. **Scoring Algorithm**: Combines technical factors with sentiment analysis for comprehensive scoring
5. **Portfolio Optimization**: Selects optimal stocks and calculates position sizes based on risk parameters

### Key Features
- **Multi-factor Scoring**: Combines technical analysis with news sentiment for holistic evaluation
- **Dynamic Allocation**: Adjusts portfolio composition based on market conditions and risk tolerance
- **Risk Management**: Considers volatility, correlation, and diversification in portfolio construction
- **Real-time Data**: Fetches current market information for up-to-date analysis
- **Configurable Parameters**: Adjustable thresholds, scoring weights, and risk parameters
- **News Integration**: Incorporates real-time news sentiment for market sentiment analysis
- **Performance Tracking**: Monitors portfolio performance and allocation efficiency

## Investment Analysis Methodology

The service implements a sophisticated investment analysis framework that combines multiple data sources and analytical techniques:

### Technical Analysis
- **Price Momentum**: Calculates short-term and medium-term price trends
- **Volatility Metrics**: Measures price volatility and risk-adjusted returns
- **Volume Analysis**: Incorporates trading volume for liquidity assessment
- **Technical Indicators**: Applies moving averages and momentum oscillators

### Sentiment Analysis
- **News Sentiment**: Analyzes financial news using VADER sentiment analysis
- **Sentiment Scoring**: Assigns numerical scores to news sentiment
- **Sentiment Boost**: Applies positive sentiment multipliers to stock scores
- **News Recency**: Weights recent news more heavily than older information

### Portfolio Construction
- **Risk-Adjusted Scoring**: Combines technical and sentiment factors with risk weights
- **Diversification**: Ensures portfolio diversity across sectors and market caps
- **Position Sizing**: Calculates optimal position sizes based on risk and conviction
- **Budget Optimization**: Maximizes budget utilization while maintaining risk parameters

## Monitoring & Observability

The service includes comprehensive monitoring using **Prometheus** and **Grafana**:

### Prometheus Metrics
- **Request Metrics**: Rate, duration, and error tracking for API endpoints
- **Business Metrics**: Budget processing, portfolio diversity, allocation success rates
- **Performance Metrics**: Latency histograms, active requests, throughput analysis
- **System Metrics**: Resource utilization, memory usage, and performance bottlenecks

### Grafana Dashboards
- **Real-time Monitoring**: Live updates every 5 seconds for immediate visibility
- **Business Intelligence**: Portfolio optimization insights and allocation efficiency
- **Performance Analytics**: Latency trends, error rate analysis, and throughput monitoring
- **Alerting**: Pre-configured alerts for service health, performance degradation, and business metrics

### Monitoring Documentation
For comprehensive monitoring setup, configuration, and advanced usage, see **[MONITORING_README.md](MONITORING_README.md)** which includes:
- Detailed Prometheus configuration and PromQL query examples
- Complete Grafana dashboard setup and customization
- Advanced alerting rules and notification configuration
- Performance optimization and security best practices
- Comprehensive troubleshooting and debugging guides

## Prerequisites

- **Python 3.8+**
- **Docker & Docker Compose**
- **Git**
- **Financial Data API Access** (for real-time stock data)
- **News API Access** (for sentiment analysis)

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd bento-ml-lang-graph
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Verify Installation
```bash
python -c "import bentoml, langgraph; print('Dependencies installed successfully!')"
```

### 4. Configure API Keys
Set up your financial data and news API credentials in environment variables or configuration files.

## Running the Service

### Option 1: Local Development (Recommended for Development)

#### Start the Service
```bash
# Start the BentoML service locally
bentoml serve service:StockResearchService --port 3000
```

#### Test the Service
```bash
# Test the research endpoint
curl -X POST http://localhost:3000/research \
  -H "Content-Type: application/json" \
  -d '{
    "budget": 10000,
    "tickers": ["AAPL", "GOOGL", "MSFT"],
    "k": 3,
    "use_news": true,
    "news_days": 14,
    "good_news_threshold": 0.25,
    "news_boost": 0.25
  }'
```

#### Check Metrics
```bash
# View Prometheus metrics
curl http://localhost:3000/metrics
```

### Option 2: Full Monitoring Stack (Production)

#### Start Complete Monitoring Stack
```bash
# Make startup script executable
chmod +x start_monitoring.sh

# Start all services (BentoML + Prometheus + Grafana)
./start_monitoring.sh
```

This will start:
- **Stock Research Service**: http://localhost:3000
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:4000 (admin/admin)

#### Manual Service Management
```bash
# Start monitoring stack
cd monitoring
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f [service_name]

# Stop services
docker-compose down
```

## Accessing Monitoring Dashboards

### Prometheus (http://localhost:9090)
- **Graph Tab**: Write PromQL queries for custom analysis
- **Targets Tab**: Check service discovery and connectivity
- **Alerts Tab**: View active alerts and alerting rules
- **Status Tab**: Monitor Prometheus server health and configuration

### Grafana (http://localhost:4000)
- **Login**: admin/admin
- **Dashboard**: "Stock Research Service - Comprehensive Dashboard"
- **Auto-refresh**: Every 5 seconds for real-time monitoring
- **Custom Panels**: Create additional visualizations as needed

### Monitoring Quick Reference
For detailed monitoring setup and advanced configuration, refer to **[MONITORING_README.md](MONITORING_README.md)**.

## Key Prometheus Queries

### Service Health
```promql
up{job="stock-research-service"}
```

### Request Rate
```promql
rate(stock_research_requests_total[5m])
```

### Latency (95th percentile)
```promql
histogram_quantile(0.95, rate(stock_research_request_duration_seconds_bucket[5m]))
```

### Error Rate
```promql
rate(stock_research_errors_total[5m])
```

### Business Metrics
```promql
# Budget efficiency
stock_research_budget_efficiency

# Portfolio diversity
stock_research_portfolio_diversity

# Total budget processed
stock_research_total_budget_processed_dollars
```

**Note**: For comprehensive PromQL examples and advanced querying techniques, see the **[MONITORING_README.md](MONITORING_README.md)**.

## Testing & Development

### Run Tests
```bash
# Run test suite
python -m pytest test_*.py

# Run specific test
python test_metrics.py
```

### Development Mode
```bash
# Start service with auto-reload
bentoml serve service:StockResearchService --reload --port 3000

# Check service health
curl http://localhost:3000/health
```

### Load Testing
```bash
# Generate multiple requests
for i in {1..10}; do
  curl -X POST http://localhost:3000/research \
    -H "Content-Type: application/json" \
    -d '{"budget": 10000, "tickers": ["AAPL", "GOOGL"], "k": 2, "use_news": true}'
  sleep 1
done
```

## Configuration

### Service Configuration
- **Port**: 3000 (configurable in startup)
- **Timeout**: 90 seconds for research operations
- **Metrics**: Auto-exposed at `/metrics` endpoint
- **Concurrent Requests**: Configurable based on system resources

### Monitoring Configuration
- **Prometheus**: 5-second scrape interval for real-time metrics
- **Grafana**: Auto-provisioning enabled for seamless setup
- **Alerts**: Pre-configured rules for service health and performance
- **Retention**: Configurable data retention policies

**For detailed monitoring configuration options, see [MONITORING_README.md](MONITORING_README.md).**

### Environment Variables
```bash
# Optional: Set custom configurations
export BENTOML_PORT=3000
export BENTOML_TIMEOUT=90
export PROMETHEUS_SCRAPE_INTERVAL=5s
export FINANCIAL_API_KEY=your_api_key
export NEWS_API_KEY=your_news_api_key
```

## Project Structure

```
bento-ml-lang-graph/
├── service.py              # BentoML service definition
├── graph.py                # LangGraph investment pipeline
├── metrics_collector.py    # Prometheus metrics collection
├── data_fetcher.py         # Stock data retrieval
├── news_fetcher.py         # News sentiment analysis
├── scorer.py               # Portfolio scoring algorithm
├── requirements.txt        # Python dependencies
├── bentofile.yaml         # BentoML configuration
├── Dockerfile              # Container configuration
├── start_monitoring.sh     # Monitoring startup script
├── MONITORING_README.md    # Detailed monitoring guide
├── monitoring/             # Monitoring infrastructure
│   ├── docker-compose.yaml
│   ├── prometheus/
│   │   ├── prometheus.yml
│   │   └── rules/
│   └── grafana/
│       └── provisioning/
└── test_*.py              # Test files
```

## Troubleshooting

### Service Won't Start
```bash
# Check dependencies
pip list | grep bentoml

# Check logs
bentoml serve service:StockResearchService --verbose
```

### No Metrics Appearing
```bash
# Verify metrics endpoint
curl http://localhost:3000/metrics

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

### Dashboard Not Loading
```bash
# Check Grafana logs
cd monitoring
docker-compose logs grafana

# Verify data source connection
# In Grafana: Configuration → Data Sources → Test Prometheus
```

### Common Issues
1. **Port conflicts**: Change ports in configuration files
2. **Docker issues**: Ensure Docker is running and accessible
3. **Network issues**: Check Docker network configuration
4. **Permission issues**: Ensure startup script is executable
5. **API key issues**: Verify financial and news API credentials

**For comprehensive troubleshooting and advanced debugging, see [MONITORING_README.md](MONITORING_README.md).**

## Performance & Scaling

### Current Performance
- **Request Processing**: ~2-5 seconds per research request
- **Concurrent Requests**: Supports multiple simultaneous requests
- **Memory Usage**: Efficient memory management with LangGraph
- **CPU Usage**: Optimized for single-instance deployment
- **Data Processing**: Handles multiple tickers and news sources efficiently

### Scaling Options
- **Horizontal Scaling**: Deploy multiple service instances behind load balancer
- **Load Balancing**: Use reverse proxy (nginx, HAProxy) for traffic distribution
- **Kubernetes**: Deploy with BentoML Kubernetes operator for orchestration
- **Cloud Deployment**: Deploy to AWS, GCP, or Azure with auto-scaling
- **Microservices**: Split into separate services for different analysis components

## Security Considerations

- **Input Validation**: Pydantic models ensure data integrity and prevent injection attacks
- **Rate Limiting**: Consider implementing request throttling to prevent abuse
- **Authentication**: Add API key or OAuth for production use and access control
- **Network Security**: Use HTTPS and proper firewall rules for secure communication
- **Data Privacy**: Ensure compliance with financial regulations (GDPR, SOX, etc.)
- **API Security**: Secure external API calls with proper authentication
- **Audit Logging**: Maintain comprehensive logs for compliance and security

## Financial Data Sources

The service integrates with multiple financial data providers to ensure comprehensive market coverage:

### Market Data
- **Real-time Prices**: Current stock prices and market data
- **Historical Data**: Price history for technical analysis
- **Volume Information**: Trading volume for liquidity analysis
- **Market Indicators**: Market-wide metrics and indices

### News Sources
- **Financial News**: Real-time financial news and announcements
- **Earnings Reports**: Company earnings and financial statements
- **Market Analysis**: Expert analysis and market commentary
- **Regulatory News**: SEC filings and regulatory announcements

## Additional Resources

- [BentoML Documentation](https://docs.bentoml.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Prometheus Query Language](https://prometheus.io/docs/prometheus/latest/querying/)
- [Grafana Dashboard Tutorials](https://grafana.com/docs/grafana/latest/dashboards/)
- [Financial API Documentation](https://developer.yahoo.com/finance/)
- [VADER Sentiment Analysis](https://github.com/cjhutto/vaderSentiment)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the monitoring documentation in **[MONITORING_README.md](MONITORING_README.md)**
3. Check service logs and metrics
4. Open an issue in the repository

---

**Note**: This service is for educational and research purposes. Investment decisions should not be based solely on automated analysis. Always consult with qualified financial advisors and conduct thorough due diligence before making investment decisions. The service provides analysis and recommendations but does not constitute financial advice. 