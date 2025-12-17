# HTTP Agent Container

Enterprise-ready HTTP agent built with Strands SDK for AWS Bedrock AgentCore Runtime deployment.

## 📁 Project Structure

```
http-agent-container/
├── agent/                  # Agent implementation
│   └── agent.py           # Slim agent logic
├── tools/                  # Custom tools
│   ├── __init__.py
│   └── custom_tools.py    # Tool implementations  
├── utils/                  # Utilities and configuration
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── model_factory.py   # Multi-provider model creation
│   └── api.py             # FastAPI endpoints
├── scripts/                # Deployment and utility scripts
│   ├── start.sh           # Container startup script
│   ├── deploy.sh          # Deploy to AgentCore
│   └── test.sh            # Test suite
├── .env                    # Environment variables
├── .env.example            # Example environment configuration
├── strands.config.json     # Agent configuration
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container definition
├── docker-compose.yml      # Docker Compose configuration
├── .dockerignore          # Docker ignore patterns
└── README.md              # This file
```

## 🚀 Quick Start

### 1. Build Container

```bash
docker build -t my-company/http-agent:latest .
```

### 2. Configure Environment

Copy `.env.example` to `.env` and configure your model provider:

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Run Locally

```bash
# With AWS SSO credentials
aws sso login --profile my-profile

# Run container
docker run -it \
  -p 8000:8000 \
  -v ~/.aws:/root/.aws:ro \
  -e ENVIRONMENT=local \
  my-company/http-agent:latest
```

### 4. Test Agent

```bash
# Health check
curl http://localhost:8000/health

# Invoke agent
curl -X POST http://localhost:8000/invoke \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is the weather in Seattle?"}'

# Streaming response
curl -X POST http://localhost:8000/invoke-stream \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Tell me about AWS"}'
```

## 🔧 Configuration

### Environment Variables (.env)

#### Core Settings
- `ENVIRONMENT`: `local` or `production`
- `LOG_LEVEL`: Logging level (INFO, DEBUG, ERROR)
- `PORT`: Local server port (default: 8000)

#### Model Provider Settings
- `MODEL_PROVIDER`: Provider to use (bedrock, openai, anthropic, ollama, cohere, mistral)
- `MODEL_ID`: Model identifier for the provider
- `MODEL_TEMPERATURE`: Temperature setting (0.0-1.0)
- `MAX_TOKENS`: Maximum tokens to generate

#### Provider-Specific Credentials

**AWS Bedrock** (default):
```bash
MODEL_PROVIDER=bedrock
MODEL_ID=anthropic.claude-sonnet-4-20250514-v1:0
AWS_REGION=us-east-1
# Uses AWS credentials from ~/.aws
```

**OpenAI**:
```bash
MODEL_PROVIDER=openai
MODEL_ID=gpt-4
OPENAI_API_KEY=sk-...
OPENAI_ORG_ID=org-... # optional
```

**Anthropic**:
```bash
MODEL_PROVIDER=anthropic
MODEL_ID=claude-3-opus-20240229
ANTHROPIC_API_KEY=sk-ant-...
```

**Ollama** (local models):
```bash
MODEL_PROVIDER=ollama
MODEL_ID=llama2
OLLAMA_HOST=http://localhost
OLLAMA_PORT=11434
```

### Agent Configuration (strands.config.json)

```json
{
  "agent": {
    "name": "http-agent",
    "version": "1.0.0",
    "protocol": "HTTP",
    "system_prompt": "Your custom system prompt"
  },
  "model": {
    "provider": "bedrock",
    "default_model_id": "anthropic.claude-sonnet-4-20250514-v1:0",
    "temperature": 0.7,
    "max_tokens": 4096
  },
  "deployment": {
    "runtime": "PYTHON_3_12",
    "type": "direct_code_deploy",
    "region": "us-east-1"
  },
  "local": {
    "port": 8000,
    "host": "0.0.0.0"
  }
}
```

## 🌐 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/info` | GET | Agent information |
| `/invoke` | POST | Synchronous invocation |
| `/invoke-stream` | POST | Streaming response |

### Request Format

```json
{
  "prompt": "Your question here",
  "session_id": "optional-session-id"
}
```

### Response Format

```json
{
  "result": "Agent response",
  "session_id": "session-id",
  "usage": {
    "input_tokens": 100,
    "output_tokens": 50
  }
}
```

## 🛠️ Available Tools

The agent comes with example tools in `tools/custom_tools.py`:

- `get_current_date()`: Returns current date/time
- `get_weather(location)`: Mock weather information
- `calculate_sum(numbers)`: Sum a list of numbers
- `search_database(query)`: Mock database search

### Adding Custom Tools

1. Add your tool function to `tools/custom_tools.py`:

```python
@tool
def my_custom_tool(param: str) -> str:
    """Tool description."""
    return f"Result for {param}"
```

2. Import in `agent/agent.py`:

```python
from tools.custom_tools import my_custom_tool

agent = Agent(
    model=model,
    tools=[get_current_date, get_weather, my_custom_tool],
    system_prompt=config.system_prompt
)
```

3. Rebuild the container

## 🚢 Deployment to AgentCore

### Prerequisites

- AWS CLI configured
- Access to Amazon Bedrock models
- Appropriate IAM permissions

### Deploy

```bash
# From within container or with mounted AWS credentials
docker run -it \
  -v ~/.aws:/root/.aws:ro \
  my-company/http-agent:latest \
  /workspace/scripts/deploy.sh
```

### Test Deployed Agent

```bash
# Using AgentCore CLI
agentcore invoke '{"prompt": "Hello!"}' --agent http-agent

# Check status
agentcore status --agent http-agent
```

## 🐳 Docker Compose

For easier local development, use Docker Compose:

```bash
# Start service
docker-compose up

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop service
docker-compose down
```

## 📦 ECR Deployment

### Push to ECR

```bash
# Authenticate to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin $ECR_REGISTRY

# Tag image
docker tag my-company/http-agent:latest \
  $ECR_REGISTRY/http-agent:latest

# Push to ECR
docker push $ECR_REGISTRY/http-agent:latest
```

### Pull from ECR

```bash
# Pull latest
docker pull $ECR_REGISTRY/http-agent:latest

# Run from ECR
docker run -it -p 8000:8000 \
  -v ~/.aws:/root/.aws:ro \
  $ECR_REGISTRY/http-agent:latest
```

## 🔍 Testing

### Local Testing

```bash
# Run test suite
./scripts/test.sh

# Test specific endpoint
curl http://localhost:8000/health
```

### Deployed Testing

```bash
# Test deployed agent
./scripts/test.sh deployed
```

## 🐛 Troubleshooting

### No AWS Credentials

Mount your AWS credentials directory:
```bash
-v ~/.aws:/root/.aws:ro
```

Or set environment variables:
```bash
-e AWS_ACCESS_KEY_ID=xxx \
-e AWS_SECRET_ACCESS_KEY=yyy
```

### Model Access Issues

1. Go to AWS Bedrock console
2. Request access to the model
3. Wait for approval
4. Verify region matches your configuration

### Port Already in Use

Change the port in `.env` or use Docker port mapping:
```bash
-p 8001:8000
```

### Container Won't Start

Check logs:
```bash
docker logs <container-id>
```

Verify configuration:
```bash
docker run -it my-company/http-agent:latest cat /workspace/.env
```

## 📚 Resources

- [Strands SDK Documentation](https://strandsagents.com/latest/documentation/)
- [AWS Bedrock AgentCore Documentation](https://aws.github.io/bedrock-agentcore-starter-toolkit/)
- [Model Provider Documentation](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/model-providers/)

## 📄 License

[Your License Here]

## 💬 Support

- Internal Slack: #ai-agents
- Email: ai-team@company.com
- GitHub Issues: [your-repo]/issues