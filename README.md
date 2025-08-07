# 🚀 Automated Multi-Language CI/CD Pipeline with Jenkins & Kubernetes

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Pipeline Flow Diagram](#pipeline-flow-diagram)
- [Quick Start](#quick-start)
- [AWS Deployment](#aws-deployment)
- [Language Support](#language-support)
- [Pipeline Stages](#pipeline-stages)
- [Configuration](#configuration)
- [Monitoring & Visualization](#monitoring--visualization)
- [AI Assistant](#ai-assistant)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)
- [Git Setup](#git-setup)
- [Contributing](#contributing)

## 🎯 Overview

This is a production-ready, fully automated CI/CD pipeline that:
- **Auto-detects** programming languages and configures build tools automatically
- **Builds, tests, and deploys** applications to Kubernetes clusters
- **Scales automatically** based on load
- **Provides intelligent insights** through AI-powered analysis
- **Visualizes everything** through comprehensive dashboards

### Key Benefits
- ✅ **Zero Configuration**: Automatic language detection and environment setup
- ✅ **Multi-Branch Support**: Works with any Git branch automatically
- ✅ **Container-First**: Everything runs in Docker containers
- ✅ **Kubernetes Native**: Deploys to K8s with auto-scaling
- ✅ **AI-Powered**: Intelligent failure analysis and optimization suggestions
- ✅ **Observable**: Rich metrics and visualization dashboards

## ✨ Features

### 🔍 Automatic Language Detection
Supports automatic detection and configuration for:
- ☕ **Java** (Maven, Gradle, Spring Boot)
- 🐍 **Python** (pip, pipenv, poetry, Django, Flask)
- 📦 **JavaScript/Node.js** (npm, yarn, pnpm, React, Angular, Vue)
- 🐹 **Go** (go modules)
- 💎 **Ruby** (bundler, Rails)
- 🔧 **C/C++** (make, cmake, autotools)
- 🦀 **Rust** (cargo)
- 🐘 **PHP** (composer, Laravel, Symfony)
- 🔷 **.NET/C#** (dotnet, nuget)

### 🏗️ Pipeline Capabilities
- **Multi-branch pipelines** with automatic branch detection
- **Parallel execution** of tests and quality checks
- **Security scanning** for vulnerabilities
- **Code quality analysis** with SonarQube
- **Container image scanning** with Trivy
- **Automatic rollback** on deployment failures
- **Blue-green deployments** for zero-downtime updates

### 📊 Monitoring & Observability
- **Grafana dashboards** for real-time metrics
- **Prometheus metrics** collection
- **Build performance tracking**
- **Resource utilization monitoring**
- **Custom alerts** for failures

### 🤖 AI-Powered Features
- **Intelligent failure analysis** with root cause detection
- **Automated fix suggestions** with confidence scoring
- **Performance optimization recommendations**
- **Resource allocation predictions**
- **Build time predictions** based on historical data

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Developer Workflow"
        A[Developer] -->|Git Push| B[GitHub/GitLab]
    end
    
    subgraph "CI/CD Pipeline"
        B -->|Webhook| C[Jenkins]
        C --> D[Language Detection]
        D --> E[Build & Test]
        E --> F[Security Scan]
        F --> G[Docker Build]
        G --> H[Push to Registry]
    end
    
    subgraph "Deployment"
        H --> I[Kubernetes Cluster]
        I --> J[Auto-scaling]
        I --> K[Load Balancer]
    end
    
    subgraph "Monitoring"
        I --> L[Prometheus]
        L --> M[Grafana]
        C --> N[AI Assistant]
    end
    
    K -->|Traffic| O[Users]
```

## 📊 Pipeline Flow Diagram

```mermaid
graph TB
    subgraph "🔄 CI/CD Pipeline Flow"
        A[Developer] -->|git commit| B[Git Repository]
        B -->|webhook trigger| C[Jenkins Pipeline]
    end
    
    subgraph "🔍 Detection Phase"
        C --> D[Language Detector]
        D -->|Python| E1[Python Build]
        D -->|Java| E2[Java Build]
        D -->|Node.js| E3[Node Build]
        D -->|Go| E4[Go Build]
        D -->|Ruby| E5[Ruby Build]
        D -->|C/C++| E6[C Build]
    end
    
    subgraph "🏗️ Build & Test Phase"
        E1 --> F[Dependencies Install]
        E2 --> F
        E3 --> F
        E4 --> F
        E5 --> F
        E6 --> F
        F --> G[Unit Tests]
        G --> H[Integration Tests]
        H --> I[Security Scan]
    end
    
    subgraph "🐳 Container Phase"
        I --> J[Docker Build]
        J --> K[Image Scan]
        K --> L[Push to Registry]
    end
    
    subgraph "☸️ Deploy Phase"
        L --> M[Kubernetes Deploy]
        M --> N[Health Checks]
        N --> O[Auto-scaling]
        O --> P[Load Balancer]
    end
    
    subgraph "📊 Monitor Phase"
        P --> Q[Prometheus Metrics]
        Q --> R[Grafana Dashboard]
        M --> S[Application Logs]
        S --> R
    end
    
    subgraph "🤖 AI Analysis"
        R --> T[AI Assistant]
        I --> T
        T --> U[Optimization Tips]
        T --> V[Failure Analysis]
        T --> W[Resource Predictions]
    end
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style D fill:#fff3e0
    style J fill:#e8f5e8
    style M fill:#fce4ec
    style T fill:#f1f8e9
```

## 🚀 Quick Start

### Prerequisites
- Jenkins 2.400+ with Kubernetes plugin
- Kubernetes cluster (1.24+)
- Docker registry access
- Git repository

## 🌩️ AWS Deployment

For complete AWS deployment with EKS, ECR, and all AWS services, follow our comprehensive guide:

📖 **[AWS Deployment Guide](AWS_DEPLOYMENT_GUIDE.md)**

This guide includes:
- ✅ Step-by-step AWS account setup
- ✅ EKS cluster creation with eksctl
- ✅ ECR repository configuration
- ✅ Jenkins installation on EKS
- ✅ CloudFormation templates for infrastructure
- ✅ Security best practices with IAM roles
- ✅ Cost optimization with spot instances
- ✅ Complete monitoring with CloudWatch
- ✅ Troubleshooting common issues

### Quick AWS Setup Commands
```bash
# 1. Configure AWS CLI
aws configure

# 2. Create VPC using CloudFormation
aws cloudformation create-stack \
  --stack-name cicd-vpc \
  --template-body file://aws-cloudformation/vpc.yaml

# 3. Create EKS Cluster
eksctl create cluster --name cicd-cluster --region us-east-1

# 4. Install Jenkins
helm install jenkins jenkins/jenkins --namespace jenkins

# 5. Create ECR Repository
aws ecr create-repository --repository-name cicd/app
```

### 1️⃣ Install Jenkins Plugins
```bash
# Required plugins (install via Jenkins UI or CLI)
- Kubernetes Plugin
- Docker Pipeline
- Pipeline: Multibranch
- SonarQube Scanner
- Slack Notification
- Blue Ocean (optional, for better UI)
```

### 2️⃣ Configure Jenkins
```bash
# Add credentials in Jenkins
1. Docker Registry credentials (ID: docker-registry)
2. Kubernetes config (ID: kubeconfig)
3. SonarQube token (ID: sonarqube-token)
4. Slack webhook (ID: slack-webhook)
```

### 3️⃣ Create Pipeline Job
```groovy
// In Jenkins, create a new Multibranch Pipeline job
// Set the Git repository URL
// The Jenkinsfile will be automatically detected
```

### 4️⃣ Configure Kubernetes
```bash
# Apply RBAC permissions for Jenkins
kubectl apply -f kubernetes-setup/jenkins-rbac.yaml

# Create namespaces
kubectl create namespace production
kubectl create namespace develop
kubectl create namespace staging
```

### 5️⃣ First Deployment
```bash
# Push code to trigger pipeline
git add .
git commit -m "Initial deployment"
git push origin main

# Pipeline will automatically:
# 1. Detect language
# 2. Build application
# 3. Run tests
# 4. Build Docker image
# 5. Deploy to Kubernetes
```

## 🌐 Language Support

### Java Applications
```yaml
Detected by: pom.xml, build.gradle, *.java files
Build Tools: Maven, Gradle
Test Framework: JUnit, TestNG
Deployment: JAR/WAR in JRE container
```

### Python Applications
```yaml
Detected by: requirements.txt, Pipfile, setup.py, *.py files
Build Tools: pip, pipenv, poetry
Test Framework: pytest, unittest
Deployment: Gunicorn/uWSGI in Python container
```

### Node.js Applications
```yaml
Detected by: package.json, *.js/*.ts files
Build Tools: npm, yarn, pnpm
Test Framework: Jest, Mocha, Jasmine
Deployment: Node.js runtime container
```

### Go Applications
```yaml
Detected by: go.mod, *.go files
Build Tools: go build
Test Framework: go test
Deployment: Scratch/Alpine container with binary
```

## 📝 Pipeline Stages

### Stage 1: 🚀 Initialization
- Sets up environment variables
- Initializes metrics collection
- Displays pipeline banner

### Stage 2: 📥 Checkout
- Clones repository
- Checks out specific branch
- Captures commit information

### Stage 3: 🔍 Language Detection
- Analyzes repository structure
- Identifies programming language
- Configures build tools

### Stage 4: 🔧 Environment Setup
- Installs language runtime
- Sets up build tools
- Configures environment variables

### Stage 5: 📦 Dependencies
- Installs project dependencies
- Caches for faster builds
- Validates dependency tree

### Stage 6: 🏗️ Build
- Compiles/builds application
- Generates artifacts
- Archives build outputs

### Stage 7: 🧪 Testing (Parallel)
- **Unit Tests**: Fast, isolated tests
- **Integration Tests**: Component interaction tests
- **Security Scan**: Vulnerability detection

### Stage 8: 📊 Code Quality
- SonarQube analysis
- Code coverage reports
- Quality gate checks

### Stage 9: 🐳 Docker Build
- Multi-stage Docker build
- Layer caching optimization
- Security scanning with Trivy

### Stage 10: 📤 Registry Push
- Tags image with version
- Pushes to Docker registry
- Updates latest tag

### Stage 11: ☸️ Kubernetes Deploy
- Applies K8s manifests
- Rolling update deployment
- Health check validation

### Stage 12: 🧪 Smoke Tests
- Endpoint availability
- Basic functionality
- Performance baseline

### Stage 13: 🤖 AI Analysis
- Performance optimization
- Resource recommendations
- Failure prediction

## ⚙️ Configuration

### Environment Variables
```bash
# Jenkins Global Configuration
DOCKER_REGISTRY_URL=registry.hub.docker.com
SONARQUBE_SERVER=https://sonar.company.com
SLACK_CHANNEL=#ci-cd-notifications

# Per-Project Configuration (in Jenkinsfile)
APP_NAME=my-application
K8S_NAMESPACE=production
```

### Kubernetes Resources
```yaml
# Customize in kubernetes-templates/
- CPU Request: 250m (default)
- CPU Limit: 1000m (default)
- Memory Request: 256Mi (default)
- Memory Limit: 1Gi (default)
- Replicas: 3 (default)
- Auto-scaling: 2-10 pods
```

### Docker Registry
```bash
# Configure in Jenkins credentials
Registry URL: registry.hub.docker.com
Username: your-username
Password: your-password/token
```

## 📊 Monitoring & Visualization

### Grafana Dashboard
Access at: `http://grafana.company.com`

**Available Metrics:**
- Build rate and success rate
- Stage duration breakdown
- Deployment frequency
- Pod resource utilization
- Application performance metrics

### Prometheus Queries
```promql
# Build success rate
(sum(jenkins_builds_success_total) / sum(jenkins_builds_total)) * 100

# Average build duration
avg(jenkins_build_duration_seconds)

# Pod CPU usage
avg(container_cpu_usage_seconds_total) by (pod)
```

### Setting Up Monitoring
```bash
# 1. Install Prometheus
kubectl apply -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/bundle.yaml

# 2. Install Grafana
kubectl apply -f monitoring/grafana-deployment.yaml

# 3. Import dashboard
# Use monitoring/grafana-dashboard.json
```

## 🤖 AI Assistant

### Features
- **Failure Analysis**: Identifies root causes of build failures
- **Fix Suggestions**: Provides actionable fixes with commands
- **Performance Optimization**: Suggests pipeline improvements
- **Resource Prediction**: Predicts optimal resource allocation

### Usage
```bash
# Analyze pipeline performance
python ai-assistant/analyze.py \
    --project my-app \
    --language Python \
    --metrics performance security quality \
    --suggest-optimizations

# Analyze build failure
python ai-assistant/failure-analyzer.py \
    --build-log http://jenkins/job/my-app/lastBuild/consoleText \
    --project my-app \
    --generate-script
```

### AI Recommendations Example
```json
{
  "optimizations": [
    {
      "category": "Build",
      "suggestion": "Enable build caching",
      "impact": "High",
      "effort": "Low"
    },
    {
      "category": "Test",
      "suggestion": "Parallelize test execution",
      "impact": "High",
      "effort": "Medium"
    }
  ]
}
```

## 🔧 Troubleshooting

### Common Issues and Solutions

#### 1. Language Detection Fails
**Problem**: Pipeline can't detect programming language
**Solution**:
```bash
# Check for project files
ls -la pom.xml package.json requirements.txt go.mod

# Manually specify in Jenkinsfile
environment {
    DETECTED_LANGUAGE = 'Python'
    BUILD_TOOL = 'pip'
}
```

#### 2. Docker Build Fails
**Problem**: Docker image build errors
**Solution**:
```bash
# Check Docker daemon
docker info

# Build locally to debug
docker build -t test .

# Check Dockerfile syntax
docker build --no-cache .
```

#### 3. Kubernetes Deployment Fails
**Problem**: Pods not starting
**Solution**:
```bash
# Check pod status
kubectl get pods -n production

# View pod logs
kubectl logs <pod-name> -n production

# Describe pod for events
kubectl describe pod <pod-name> -n production

# Check resource quotas
kubectl describe resourcequota -n production
```

#### 4. Tests Failing
**Problem**: Unit or integration tests fail
**Solution**:
```bash
# Run tests locally
npm test  # or mvn test, pytest, etc.

# Check test reports
cat target/surefire-reports/*.xml

# Increase test timeout
timeout(time: 20, unit: 'MINUTES') {
    sh 'npm test'
}
```

#### 5. Out of Memory Errors
**Problem**: Container runs out of memory
**Solution**:
```yaml
# Increase memory in deployment.yaml
resources:
  limits:
    memory: "2Gi"  # Increase from 1Gi
  requests:
    memory: "512Mi"  # Increase from 256Mi
```

### Debug Mode
Enable debug mode in Jenkinsfile:
```groovy
environment {
    DEBUG = 'true'
    VERBOSE_LOGGING = 'true'
}
```

### Logs Location
- **Jenkins Logs**: `/var/jenkins_home/jobs/<job>/builds/<number>/log`
- **Container Logs**: `kubectl logs <pod> -n <namespace>`
- **Application Logs**: `/app/logs/` inside container

## 📚 Best Practices

### 1. Security
- ✅ Never commit secrets to Git
- ✅ Use Kubernetes secrets for sensitive data
- ✅ Run containers as non-root user
- ✅ Scan images for vulnerabilities
- ✅ Implement network policies

### 2. Performance
- ✅ Use Docker layer caching
- ✅ Parallelize independent stages
- ✅ Cache dependencies between builds
- ✅ Optimize Docker images (multi-stage)
- ✅ Use appropriate resource limits

### 3. Reliability
- ✅ Implement health checks
- ✅ Use readiness/liveness probes
- ✅ Configure pod disruption budgets
- ✅ Implement circuit breakers
- ✅ Set up monitoring alerts

### 4. Maintainability
- ✅ Keep Dockerfiles simple
- ✅ Version your deployments
- ✅ Document configuration changes
- ✅ Use GitOps practices
- ✅ Regular dependency updates

## 🛠️ Advanced Configuration

### Custom Language Support
Add support for new languages by extending `scripts/language-detector.sh`:
```bash
detect_mylang() {
    if [[ -f "mylang.config" ]]; then
        DETECTED_LANGUAGE="MyLang"
        BUILD_TOOL="mylang-build"
        # ... set other variables
    fi
}
```

### Custom Deployment Strategies
Implement blue-green or canary deployments:
```yaml
# In deployment.yaml
spec:
  strategy:
    type: BlueGreen  # or Canary
    blueGreen:
      activeService: my-app-active
      previewService: my-app-preview
```

### Integration with External Services
```groovy
// In Jenkinsfile
stage('External Integration') {
    steps {
        // Send to external monitoring
        sh 'curl -X POST https://monitoring.api/deployment'
        
        // Update feature flags
        sh 'curl -X PUT https://featureflags.api/toggle'
    }
}
```

## 📈 Metrics and KPIs

Track these metrics for pipeline health:

| Metric | Target | Current |
|--------|--------|---------|
| Build Success Rate | >95% | - |
| Average Build Time | <10 min | - |
| Deployment Frequency | >5/day | - |
| MTTR (Mean Time To Recovery) | <1 hour | - |
| Test Coverage | >80% | - |
| Security Scan Pass Rate | 100% | - |

## 📝 Git Setup

### Initialize Git Repository

```bash
# 1. Initialize git repository
git init

# 2. Add all files
git add .

# 3. Create initial commit
git commit -m "Initial commit: Production-ready CI/CD Pipeline with Jenkins & Kubernetes"

# 4. Create repository on GitHub
# Go to https://github.com/new and create a new repository

# 5. Add remote origin (replace with your repository URL)
git remote add origin https://github.com/YOUR_USERNAME/cicd-pipeline.git

# 6. Push to GitHub
git branch -M main
git push -u origin main
```

### Repository Structure for Git
```
cicd-pipeline/
├── README.md                    # Main documentation
├── AWS_DEPLOYMENT_GUIDE.md      # AWS deployment guide
├── Jenkinsfile                  # Main pipeline orchestrator
├── scripts/
│   └── language-detector.sh    # Language detection script
├── dockerfiles/                # Optimized Dockerfiles
│   ├── Dockerfile.java
│   ├── Dockerfile.python
│   ├── Dockerfile.node
│   ├── Dockerfile.go
│   ├── Dockerfile.ruby
│   └── Dockerfile.c
├── kubernetes-templates/        # K8s configurations
│   ├── namespace.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── hpa.yaml
│   ├── configmap.yaml
│   └── secret.yaml
├── aws-cloudformation/          # AWS infrastructure as code
│   └── vpc.yaml
├── monitoring/
│   └── grafana-dashboard.json
├── ai-assistant/
│   ├── analyze.py
│   ├── failure-analyzer.py
│   └── requirements.txt
└── .gitignore
```

### Create .gitignore
```bash
cat > .gitignore <<EOF
# IDE files
.idea/
.vscode/
*.swp
*.swo
*~

# OS files
.DS_Store
Thumbs.db

# Python
__pycache__/
*.py[cod]
*$py.class
.Python
env/
venv/
.env

# Java
target/
*.class
*.jar
*.war

# Node.js
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Docker
.dockerignore

# Kubernetes
*.kubeconfig

# Secrets
*.pem
*.key
secrets.yaml
*-secret.yaml

# Logs
*.log
logs/

# Temporary files
*.tmp
*.bak
*.backup
EOF

git add .gitignore
git commit -m "Add .gitignore file"
```

### GitHub Actions Integration (Optional)
```yaml
# Create .github/workflows/validate.yml
name: Validate Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Validate Jenkinsfile
      run: |
        # Install Jenkins CLI
        wget http://localhost:8080/jnlpJars/jenkins-cli.jar
        java -jar jenkins-cli.jar -s http://localhost:8080/ declarative-linter < Jenkinsfile
    
    - name: Validate Kubernetes manifests
      run: |
        kubectl apply --dry-run=client -f kubernetes-templates/
    
    - name: Test language detection
      run: |
        chmod +x scripts/language-detector.sh
        ./scripts/language-detector.sh
```

### Branch Protection Rules
Configure in GitHub repository settings:
1. Go to Settings → Branches
2. Add rule for `main` branch:
   - ✅ Require pull request reviews
   - ✅ Dismiss stale pull request approvals
   - ✅ Require status checks to pass
   - ✅ Require branches to be up to date
   - ✅ Include administrators

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup
```bash
# Clone repository
git clone https://github.com/yourorg/cicd-pipeline.git

# Install dependencies
npm install  # or appropriate for your language

# Run tests
npm test

# Submit PR
git checkout -b feature/your-feature
git commit -m "Add your feature"
git push origin feature/your-feature
```

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Jenkins Community for excellent plugins
- Kubernetes for container orchestration
- Docker for containerization
- Open source contributors

## 📞 Support

- 📧 Email: devops@company.com
- 💬 Slack: #ci-cd-support
- 📚 Wiki: https://wiki.company.com/cicd
- 🐛 Issues: https://github.com/yourorg/cicd-pipeline/issues

---

**Built with ❤️ by the DevOps Team** 