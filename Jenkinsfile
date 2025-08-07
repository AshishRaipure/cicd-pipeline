@Library('shared-pipeline-library') _

pipeline {
    agent {
        kubernetes {
            yaml """
apiVersion: v1
kind: Pod
metadata:
  labels:
    jenkins: worker
spec:
  serviceAccountName: jenkins
  containers:
  - name: docker
    image: docker:24.0.5-dind
    ttyEnabled: true
    privileged: true
    volumeMounts:
    - name: docker-sock
      mountPath: /var/run/docker.sock
  - name: kubectl
    image: bitnami/kubectl:latest
    command: ['cat']
    ttyEnabled: true
  - name: helm
    image: alpine/helm:latest
    command: ['cat']
    ttyEnabled: true
  volumes:
  - name: docker-sock
    hostPath:
      path: /var/run/docker.sock
"""
        }
    }

    environment {
        // Docker Registry Configuration
        DOCKER_REGISTRY = credentials('docker-registry')
        DOCKER_REGISTRY_URL = 'registry.hub.docker.com'
        
        // Kubernetes Configuration
        KUBECONFIG = credentials('kubeconfig')
        K8S_NAMESPACE = "${env.BRANCH_NAME == 'main' ? 'production' : env.BRANCH_NAME}"
        
        // Application Configuration
        APP_NAME = "${env.JOB_NAME.tokenize('/')[0]}"
        APP_VERSION = "${env.BUILD_NUMBER}-${env.GIT_COMMIT.take(7)}"
        
        // Notification Configuration
        SLACK_CHANNEL = '#ci-cd-notifications'
        EMAIL_RECIPIENTS = 'devops-team@company.com'
        
        // AI Assistant Configuration
        AI_ASSISTANT_ENABLED = 'true'
        SONARQUBE_SERVER = 'sonarqube-server'
    }

    options {
        timestamps()
        timeout(time: 1, unit: 'HOURS')
        buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '10'))
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    triggers {
        // Trigger on any push to any branch
        githubPush()
        // Poll SCM every 5 minutes as backup
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('🚀 Pipeline Initialization') {
            steps {
                script {
                    // Visual banner for pipeline start
                    echo """
                    ╔══════════════════════════════════════════════════════════════╗
                    ║                  🚀 CI/CD Pipeline Started                   ║
                    ║━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━║
                    ║ 📦 Project: ${APP_NAME}                                      ║
                    ║ 🌿 Branch: ${env.BRANCH_NAME}                                ║
                    ║ 🔢 Build: #${env.BUILD_NUMBER}                               ║
                    ║ 📅 Time: ${new Date().format('yyyy-MM-dd HH:mm:ss')}        ║
                    ╚══════════════════════════════════════════════════════════════╝
                    """
                    
                    // Initialize metrics collection
                    initializeMetrics()
                }
            }
        }

        stage('📥 Checkout Code') {
            steps {
                script {
                    visualStageHeader('Checkout Code', '📥')
                }
                checkout scm
                script {
                    env.GIT_COMMIT_MSG = sh(
                        script: 'git log -1 --pretty=%B',
                        returnStdout: true
                    ).trim()
                    env.GIT_AUTHOR = sh(
                        script: 'git log -1 --pretty=%ae',
                        returnStdout: true
                    ).trim()
                }
            }
        }

        stage('🔍 Language Detection') {
            steps {
                script {
                    visualStageHeader('Language Detection', '🔍')
                    
                    // Detect programming language
                    def languageInfo = detectLanguage()
                    env.DETECTED_LANGUAGE = languageInfo.language
                    env.BUILD_TOOL = languageInfo.buildTool
                    env.PACKAGE_MANAGER = languageInfo.packageManager
                    env.TEST_FRAMEWORK = languageInfo.testFramework
                    
                    echo """
                    ┌─────────────────────────────────────────┐
                    │ 🔍 Language Detection Results           │
                    ├─────────────────────────────────────────┤
                    │ Language: ${env.DETECTED_LANGUAGE}     │
                    │ Build Tool: ${env.BUILD_TOOL}          │
                    │ Package Manager: ${env.PACKAGE_MANAGER}│
                    │ Test Framework: ${env.TEST_FRAMEWORK}  │
                    └─────────────────────────────────────────┘
                    """
                }
            }
        }

        stage('🔧 Environment Setup') {
            steps {
                script {
                    visualStageHeader('Environment Setup', '🔧')
                    
                    // Setup language-specific environment
                    setupEnvironment(env.DETECTED_LANGUAGE)
                    
                    // Install dependencies
                    installDependencies(env.DETECTED_LANGUAGE, env.PACKAGE_MANAGER)
                }
            }
        }

        stage('🏗️ Build Application') {
            steps {
                script {
                    visualStageHeader('Build Application', '🏗️')
                    
                    // Build based on detected language
                    buildApplication(env.DETECTED_LANGUAGE, env.BUILD_TOOL)
                    
                    // Archive artifacts
                    archiveArtifacts artifacts: '**/target/**,**/dist/**,**/build/**', 
                                   allowEmptyArchive: true
                }
            }
        }

        stage('🧪 Run Tests') {
            parallel {
                stage('Unit Tests') {
                    steps {
                        script {
                            visualStageHeader('Unit Tests', '🧪')
                            runTests('unit', env.DETECTED_LANGUAGE, env.TEST_FRAMEWORK)
                        }
                    }
                }
                
                stage('Integration Tests') {
                    steps {
                        script {
                            visualStageHeader('Integration Tests', '🔗')
                            runTests('integration', env.DETECTED_LANGUAGE, env.TEST_FRAMEWORK)
                        }
                    }
                }
                
                stage('Security Scan') {
                    steps {
                        script {
                            visualStageHeader('Security Scan', '🔒')
                            runSecurityScan(env.DETECTED_LANGUAGE)
                        }
                    }
                }
            }
        }

        stage('📊 Code Quality Analysis') {
            steps {
                script {
                    visualStageHeader('Code Quality Analysis', '📊')
                    
                    // Run SonarQube analysis
                    withSonarQubeEnv(SONARQUBE_SERVER) {
                        runCodeQualityAnalysis(env.DETECTED_LANGUAGE)
                    }
                    
                    // Quality gate
                    timeout(time: 10, unit: 'MINUTES') {
                        waitForQualityGate abortPipeline: false
                    }
                }
            }
        }

        stage('🐳 Build Docker Image') {
            steps {
                script {
                    visualStageHeader('Build Docker Image', '🐳')
                    
                    container('docker') {
                        // Generate optimized Dockerfile if not exists
                        if (!fileExists('Dockerfile')) {
                            generateDockerfile(env.DETECTED_LANGUAGE)
                        }
                        
                        // Build Docker image
                        def imageName = "${DOCKER_REGISTRY_URL}/${APP_NAME}:${APP_VERSION}"
                        sh """
                            docker build -t ${imageName} .
                            docker tag ${imageName} ${DOCKER_REGISTRY_URL}/${APP_NAME}:latest
                        """
                        
                        // Scan image for vulnerabilities
                        sh "docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image ${imageName}"
                    }
                }
            }
        }

        stage('📤 Push to Registry') {
            when {
                anyOf {
                    branch 'main'
                    branch 'develop'
                    branch pattern: "release/.*", comparator: "REGEXP"
                }
            }
            steps {
                script {
                    visualStageHeader('Push to Registry', '📤')
                    
                    container('docker') {
                        withCredentials([usernamePassword(
                            credentialsId: 'docker-registry',
                            usernameVariable: 'DOCKER_USER',
                            passwordVariable: 'DOCKER_PASS'
                        )]) {
                            sh """
                                echo \$DOCKER_PASS | docker login -u \$DOCKER_USER --password-stdin ${DOCKER_REGISTRY_URL}
                                docker push ${DOCKER_REGISTRY_URL}/${APP_NAME}:${APP_VERSION}
                                docker push ${DOCKER_REGISTRY_URL}/${APP_NAME}:latest
                            """
                        }
                    }
                }
            }
        }

        stage('☸️ Deploy to Kubernetes') {
            when {
                anyOf {
                    branch 'main'
                    branch 'develop'
                }
            }
            steps {
                script {
                    visualStageHeader('Deploy to Kubernetes', '☸️')
                    
                    container('kubectl') {
                        // Generate Kubernetes manifests if not exists
                        if (!fileExists('k8s/deployment.yaml')) {
                            generateKubernetesManifests(env.DETECTED_LANGUAGE)
                        }
                        
                        // Apply Kubernetes configurations
                        sh """
                            kubectl apply -f k8s/namespace.yaml || true
                            kubectl apply -f k8s/configmap.yaml -n ${K8S_NAMESPACE}
                            kubectl apply -f k8s/secret.yaml -n ${K8S_NAMESPACE}
                            kubectl apply -f k8s/deployment.yaml -n ${K8S_NAMESPACE}
                            kubectl apply -f k8s/service.yaml -n ${K8S_NAMESPACE}
                            kubectl apply -f k8s/ingress.yaml -n ${K8S_NAMESPACE}
                            kubectl apply -f k8s/hpa.yaml -n ${K8S_NAMESPACE}
                            
                            # Wait for deployment to be ready
                            kubectl rollout status deployment/${APP_NAME} -n ${K8S_NAMESPACE} --timeout=5m
                        """
                        
                        // Get deployment info
                        sh """
                            echo "📊 Deployment Status:"
                            kubectl get pods -n ${K8S_NAMESPACE} -l app=${APP_NAME}
                            echo "🌐 Service Endpoints:"
                            kubectl get svc -n ${K8S_NAMESPACE} -l app=${APP_NAME}
                            echo "🔗 Ingress Rules:"
                            kubectl get ingress -n ${K8S_NAMESPACE} -l app=${APP_NAME}
                        """
                    }
                }
            }
        }

        stage('🧪 Smoke Tests') {
            when {
                anyOf {
                    branch 'main'
                    branch 'develop'
                }
            }
            steps {
                script {
                    visualStageHeader('Smoke Tests', '🧪')
                    runSmokeTests()
                }
            }
        }

        stage('📈 Performance Tests') {
            when {
                branch 'main'
            }
            steps {
                script {
                    visualStageHeader('Performance Tests', '📈')
                    runPerformanceTests()
                }
            }
        }

        stage('🤖 AI Analysis & Optimization') {
            when {
                expression { env.AI_ASSISTANT_ENABLED == 'true' }
            }
            steps {
                script {
                    visualStageHeader('AI Analysis & Optimization', '🤖')
                    runAIAnalysis()
                }
            }
        }
    }

    post {
        always {
            script {
                // Collect and display metrics
                displayPipelineMetrics()
                
                // Generate reports
                generateReports()
                
                // Clean workspace
                cleanWs()
            }
        }
        
        success {
            script {
                visualStageHeader('Pipeline Success', '✅')
                sendNotification('SUCCESS', "🎉 Pipeline succeeded for ${APP_NAME} on ${env.BRANCH_NAME}")
            }
        }
        
        failure {
            script {
                visualStageHeader('Pipeline Failed', '❌')
                sendNotification('FAILURE', "❌ Pipeline failed for ${APP_NAME} on ${env.BRANCH_NAME}")
                
                // AI-assisted failure analysis
                if (env.AI_ASSISTANT_ENABLED == 'true') {
                    analyzeFailure()
                }
            }
        }
        
        unstable {
            script {
                visualStageHeader('Pipeline Unstable', '⚠️')
                sendNotification('UNSTABLE', "⚠️ Pipeline unstable for ${APP_NAME} on ${env.BRANCH_NAME}")
            }
        }
    }
}

// Helper Functions

def visualStageHeader(stageName, icon) {
    echo """
    ╔════════════════════════════════════════════════════════════════╗
    ║ ${icon} ${stageName.padRight(58)} ║
    ╚════════════════════════════════════════════════════════════════╝
    """
}

def detectLanguage() {
    def languageInfo = [:]
    
    // Check for language-specific files
    if (fileExists('pom.xml') || fileExists('build.gradle')) {
        languageInfo.language = 'Java'
        languageInfo.buildTool = fileExists('pom.xml') ? 'Maven' : 'Gradle'
        languageInfo.packageManager = languageInfo.buildTool
        languageInfo.testFramework = 'JUnit'
    } else if (fileExists('requirements.txt') || fileExists('setup.py') || fileExists('Pipfile')) {
        languageInfo.language = 'Python'
        languageInfo.buildTool = 'setuptools'
        languageInfo.packageManager = fileExists('Pipfile') ? 'pipenv' : 'pip'
        languageInfo.testFramework = 'pytest'
    } else if (fileExists('package.json')) {
        languageInfo.language = 'JavaScript/Node.js'
        languageInfo.buildTool = 'npm'
        languageInfo.packageManager = fileExists('yarn.lock') ? 'yarn' : 'npm'
        languageInfo.testFramework = 'jest'
    } else if (fileExists('go.mod')) {
        languageInfo.language = 'Go'
        languageInfo.buildTool = 'go'
        languageInfo.packageManager = 'go mod'
        languageInfo.testFramework = 'go test'
    } else if (fileExists('Gemfile')) {
        languageInfo.language = 'Ruby'
        languageInfo.buildTool = 'rake'
        languageInfo.packageManager = 'bundler'
        languageInfo.testFramework = 'rspec'
    } else if (fileExists('Makefile') && (fileExists('main.c') || fileExists('main.cpp'))) {
        languageInfo.language = 'C/C++'
        languageInfo.buildTool = 'make'
        languageInfo.packageManager = 'apt/yum'
        languageInfo.testFramework = 'gtest'
    } else if (fileExists('Cargo.toml')) {
        languageInfo.language = 'Rust'
        languageInfo.buildTool = 'cargo'
        languageInfo.packageManager = 'cargo'
        languageInfo.testFramework = 'cargo test'
    } else if (fileExists('composer.json')) {
        languageInfo.language = 'PHP'
        languageInfo.buildTool = 'composer'
        languageInfo.packageManager = 'composer'
        languageInfo.testFramework = 'phpunit'
    } else {
        // Use AI to detect language from file extensions
        def files = sh(script: 'find . -type f -name "*.*" | head -20', returnStdout: true).trim()
        languageInfo = aiDetectLanguage(files)
    }
    
    return languageInfo
}

def setupEnvironment(language) {
    switch(language) {
        case 'Java':
            sh 'java -version'
            break
        case 'Python':
            sh 'python --version'
            sh 'pip install --upgrade pip'
            break
        case 'JavaScript/Node.js':
            sh 'node --version'
            sh 'npm --version'
            break
        case 'Go':
            sh 'go version'
            break
        case 'Ruby':
            sh 'ruby --version'
            sh 'gem install bundler'
            break
        case 'C/C++':
            sh 'gcc --version'
            break
        default:
            echo "Setting up generic environment for ${language}"
    }
}

def installDependencies(language, packageManager) {
    echo "📦 Installing dependencies with ${packageManager}..."
    
    switch(packageManager) {
        case 'Maven':
            sh 'mvn clean install -DskipTests'
            break
        case 'Gradle':
            sh './gradlew clean build -x test'
            break
        case 'pip':
            sh 'pip install -r requirements.txt'
            break
        case 'pipenv':
            sh 'pipenv install --dev'
            break
        case 'npm':
            sh 'npm ci'
            break
        case 'yarn':
            sh 'yarn install --frozen-lockfile'
            break
        case 'go mod':
            sh 'go mod download'
            break
        case 'bundler':
            sh 'bundle install'
            break
        case 'cargo':
            sh 'cargo fetch'
            break
        case 'composer':
            sh 'composer install'
            break
        default:
            echo "No specific package manager detected"
    }
}

def buildApplication(language, buildTool) {
    echo "🏗️ Building application with ${buildTool}..."
    
    switch(buildTool) {
        case 'Maven':
            sh 'mvn clean package'
            break
        case 'Gradle':
            sh './gradlew build'
            break
        case 'setuptools':
            sh 'python setup.py build'
            break
        case 'npm':
            sh 'npm run build'
            break
        case 'go':
            sh 'go build -o app'
            break
        case 'rake':
            sh 'rake build'
            break
        case 'make':
            sh 'make all'
            break
        case 'cargo':
            sh 'cargo build --release'
            break
        default:
            echo "Using generic build for ${language}"
    }
}

def runTests(testType, language, testFramework) {
    echo "🧪 Running ${testType} tests with ${testFramework}..."
    
    try {
        switch(testFramework) {
            case 'JUnit':
                sh testType == 'unit' ? 'mvn test' : 'mvn verify'
                break
            case 'pytest':
                sh "pytest tests/${testType} --junitxml=test-results/${testType}.xml --cov=. --cov-report=xml"
                break
            case 'jest':
                sh "npm run test:${testType}"
                break
            case 'go test':
                sh "go test ./... -v"
                break
            case 'rspec':
                sh "rspec spec/${testType}"
                break
            case 'gtest':
                sh "./run_tests --type=${testType}"
                break
            case 'cargo test':
                sh "cargo test"
                break
            case 'phpunit':
                sh "phpunit tests/${testType}"
                break
            default:
                echo "Running generic ${testType} tests"
        }
        
        // Publish test results
        junit "**/test-results/*.xml"
    } catch (Exception e) {
        echo "⚠️ ${testType} tests failed: ${e.message}"
        currentBuild.result = 'UNSTABLE'
    }
}

def runSecurityScan(language) {
    echo "🔒 Running security scan for ${language}..."
    
    // Run language-specific security tools
    switch(language) {
        case 'Java':
            sh 'mvn org.owasp:dependency-check-maven:check || true'
            break
        case 'Python':
            sh 'pip install safety && safety check || true'
            sh 'pip install bandit && bandit -r . || true'
            break
        case 'JavaScript/Node.js':
            sh 'npm audit || true'
            break
        case 'Go':
            sh 'go list -m all | nancy sleuth || true'
            break
        case 'Ruby':
            sh 'bundle audit || true'
            break
        default:
            echo "Running generic security scan"
    }
    
    // Run container scanning if Docker is used
    if (fileExists('Dockerfile')) {
        sh 'docker run --rm -v "$PWD":/src aquasec/trivy fs /src || true'
    }
}

def runCodeQualityAnalysis(language) {
    def sonarArgs = "-Dsonar.projectKey=${APP_NAME} -Dsonar.projectName=${APP_NAME}"
    
    switch(language) {
        case 'Java':
            sh "mvn sonar:sonar ${sonarArgs}"
            break
        case 'Python':
            sh "sonar-scanner ${sonarArgs} -Dsonar.python.coverage.reportPaths=coverage.xml"
            break
        case 'JavaScript/Node.js':
            sh "sonar-scanner ${sonarArgs} -Dsonar.javascript.lcov.reportPaths=coverage/lcov.info"
            break
        default:
            sh "sonar-scanner ${sonarArgs}"
    }
}

def generateDockerfile(language) {
    def dockerfileContent = ''
    
    switch(language) {
        case 'Java':
            dockerfileContent = readFile('dockerfiles/Dockerfile.java')
            break
        case 'Python':
            dockerfileContent = readFile('dockerfiles/Dockerfile.python')
            break
        case 'JavaScript/Node.js':
            dockerfileContent = readFile('dockerfiles/Dockerfile.node')
            break
        case 'Go':
            dockerfileContent = readFile('dockerfiles/Dockerfile.go')
            break
        case 'Ruby':
            dockerfileContent = readFile('dockerfiles/Dockerfile.ruby')
            break
        case 'C/C++':
            dockerfileContent = readFile('dockerfiles/Dockerfile.c')
            break
        default:
            dockerfileContent = readFile('dockerfiles/Dockerfile.generic')
    }
    
    writeFile file: 'Dockerfile', text: dockerfileContent
}

def generateKubernetesManifests(language) {
    sh """
        mkdir -p k8s
        cp kubernetes-templates/*.yaml k8s/
        
        # Replace placeholders
        find k8s -name "*.yaml" -exec sed -i 's/{{APP_NAME}}/${APP_NAME}/g' {} \\;
        find k8s -name "*.yaml" -exec sed -i 's/{{APP_VERSION}}/${APP_VERSION}/g' {} \\;
        find k8s -name "*.yaml" -exec sed -i 's/{{NAMESPACE}}/${K8S_NAMESPACE}/g' {} \\;
        find k8s -name "*.yaml" -exec sed -i 's/{{DOCKER_IMAGE}}/${DOCKER_REGISTRY_URL}\\/${APP_NAME}:${APP_VERSION}/g' {} \\;
    """
}

def runSmokeTests() {
    echo "🧪 Running smoke tests..."
    
    // Get service endpoint
    def serviceEndpoint = sh(
        script: "kubectl get svc ${APP_NAME} -n ${K8S_NAMESPACE} -o jsonpath='{.status.loadBalancer.ingress[0].ip}'",
        returnStdout: true
    ).trim()
    
    // Basic health check
    sh """
        curl -f http://${serviceEndpoint}/health || exit 1
        echo "✅ Health check passed"
    """
    
    // Additional smoke tests based on language
    sh """
        curl -f http://${serviceEndpoint}/api/version || exit 1
        echo "✅ Version endpoint check passed"
    """
}

def runPerformanceTests() {
    echo "📈 Running performance tests..."
    
    // Run load testing with k6
    sh """
        docker run -i loadimpact/k6 run - <performance-tests/load-test.js
    """
}

def runAIAnalysis() {
    echo "🤖 Running AI-powered analysis..."
    
    // Analyze code quality
    sh """
        python ai-assistant/analyze.py \
            --project ${APP_NAME} \
            --language ${env.DETECTED_LANGUAGE} \
            --metrics performance,security,quality \
            --suggest-optimizations
    """
    
    // Get AI recommendations
    def recommendations = readFile('ai-recommendations.json')
    echo "📋 AI Recommendations: ${recommendations}"
}

def analyzeFailure() {
    echo "🤖 AI-powered failure analysis..."
    
    sh """
        python ai-assistant/failure-analyzer.py \
            --build-log ${env.BUILD_URL}/consoleText \
            --project ${APP_NAME} \
            --suggest-fixes
    """
    
    def analysis = readFile('failure-analysis.md')
    echo "📋 Failure Analysis:\n${analysis}"
}

def initializeMetrics() {
    env.PIPELINE_START_TIME = System.currentTimeMillis()
    env.METRICS = [:]
}

def displayPipelineMetrics() {
    def duration = System.currentTimeMillis() - env.PIPELINE_START_TIME.toLong()
    def minutes = (duration / 60000).intValue()
    def seconds = ((duration % 60000) / 1000).intValue()
    
    echo """
    ╔════════════════════════════════════════════════════════════════╗
    ║                    📊 Pipeline Metrics                         ║
    ╠════════════════════════════════════════════════════════════════╣
    ║ ⏱️  Total Duration: ${minutes}m ${seconds}s                    ║
    ║ 📦 Build Number: ${env.BUILD_NUMBER}                           ║
    ║ 🌿 Branch: ${env.BRANCH_NAME}                                  ║
    ║ 💻 Language: ${env.DETECTED_LANGUAGE}                          ║
    ║ 🐳 Docker Image: ${APP_NAME}:${APP_VERSION}                    ║
    ║ ☸️  Kubernetes Namespace: ${K8S_NAMESPACE}                     ║
    ╚════════════════════════════════════════════════════════════════╝
    """
}

def generateReports() {
    // Generate HTML report
    publishHTML([
        allowMissing: false,
        alwaysLinkToLastBuild: true,
        keepAll: true,
        reportDir: 'reports',
        reportFiles: 'index.html',
        reportName: 'Pipeline Report',
        reportTitles: 'CI/CD Pipeline Report'
    ])
}

def sendNotification(status, message) {
    // Slack notification
    if (env.SLACK_CHANNEL) {
        slackSend(
            channel: env.SLACK_CHANNEL,
            color: status == 'SUCCESS' ? 'good' : status == 'FAILURE' ? 'danger' : 'warning',
            message: message
        )
    }
    
    // Email notification
    emailext(
        to: env.EMAIL_RECIPIENTS,
        subject: "${status}: ${APP_NAME} - Build #${env.BUILD_NUMBER}",
        body: """
            <h2>${status}: ${APP_NAME}</h2>
            <p><strong>Branch:</strong> ${env.BRANCH_NAME}</p>
            <p><strong>Build:</strong> #${env.BUILD_NUMBER}</p>
            <p><strong>Commit:</strong> ${env.GIT_COMMIT}</p>
            <p><strong>Author:</strong> ${env.GIT_AUTHOR}</p>
            <p><strong>Message:</strong> ${env.GIT_COMMIT_MSG}</p>
            <p><strong>View Build:</strong> <a href="${env.BUILD_URL}">${env.BUILD_URL}</a></p>
        """,
        mimeType: 'text/html'
    )
}

def aiDetectLanguage(files) {
    // AI-based language detection fallback
    sh """
        python ai-assistant/detect-language.py --files '${files}' > language-info.json
    """
    
    def info = readJSON file: 'language-info.json'
    return info
} 