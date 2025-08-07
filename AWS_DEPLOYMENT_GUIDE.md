# 🚀 AWS Deployment Guide - Complete CI/CD Pipeline

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [AWS Account Setup](#aws-account-setup)
3. [Infrastructure Setup](#infrastructure-setup)
4. [EKS Cluster Creation](#eks-cluster-creation)
5. [Jenkins Installation](#jenkins-installation)
6. [ECR Setup](#ecr-setup)
7. [Pipeline Configuration](#pipeline-configuration)
8. [Monitoring Setup](#monitoring-setup)
9. [Security Configuration](#security-configuration)
10. [Cost Optimization](#cost-optimization)
11. [Troubleshooting](#troubleshooting)

## 🎯 Prerequisites

### Required Tools Installation

```bash
# 1. Install AWS CLI (Windows)
# Download from: https://aws.amazon.com/cli/
# Or use PowerShell:
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi

# 2. Install AWS CLI (Mac/Linux)
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# 3. Install kubectl
# Windows:
curl -LO "https://dl.k8s.io/release/v1.28.0/bin/windows/amd64/kubectl.exe"

# Mac/Linux:
curl -LO "https://dl.k8s.io/release/v1.28.0/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/

# 4. Install eksctl
# Windows (using Chocolatey):
choco install eksctl

# Mac/Linux:
curl --silent --location "https://github.com/weaveworks/eksctl/releases/latest/download/eksctl_$(uname -s)_amd64.tar.gz" | tar xz -C /tmp
sudo mv /tmp/eksctl /usr/local/bin

# 5. Install Helm
# Windows:
choco install kubernetes-helm

# Mac/Linux:
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

## 📦 Step 1: AWS Account Setup

### 1.1 Create AWS Account
1. Go to [https://aws.amazon.com](https://aws.amazon.com)
2. Click "Create an AWS Account"
3. Follow the registration process
4. Add payment method (required even for free tier)

### 1.2 Create IAM User for CI/CD

```bash
# Configure AWS CLI with your credentials
aws configure
# Enter:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region: us-east-1
# - Default output format: json
```

### 1.3 Create IAM Role for EKS

Create file `eks-iam-role.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "eks.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Create the role:
```bash
aws iam create-role \
  --role-name eksServiceRole \
  --assume-role-policy-document file://eks-iam-role.json

aws iam attach-role-policy \
  --role-name eksServiceRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy
```

## 🏗️ Step 2: Infrastructure Setup

### 2.1 Create VPC using CloudFormation

```bash
# Create VPC stack
aws cloudformation create-stack \
  --stack-name cicd-vpc \
  --template-body file://aws-cloudformation/vpc.yaml \
  --parameters ParameterKey=EnvironmentName,ParameterValue=CICD

# Wait for stack to complete (5-10 minutes)
aws cloudformation wait stack-create-complete --stack-name cicd-vpc

# Get VPC outputs
aws cloudformation describe-stacks \
  --stack-name cicd-vpc \
  --query 'Stacks[0].Outputs'
```

### 2.2 Create Security Groups

```bash
# Create security group for Jenkins
aws ec2 create-security-group \
  --group-name jenkins-sg \
  --description "Security group for Jenkins" \
  --vpc-id <VPC_ID>

# Allow Jenkins ports
aws ec2 authorize-security-group-ingress \
  --group-id <JENKINS_SG_ID> \
  --protocol tcp \
  --port 8080 \
  --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
  --group-id <JENKINS_SG_ID> \
  --protocol tcp \
  --port 50000 \
  --cidr 10.0.0.0/16
```

## ☸️ Step 3: EKS Cluster Creation

### 3.1 Create EKS Cluster Configuration

Create file `eks-cluster-config.yaml`:
```yaml
apiVersion: eksctl.io/v1alpha5
kind: ClusterConfig

metadata:
  name: cicd-cluster
  region: us-east-1
  version: "1.28"

vpc:
  id: "vpc-xxxxxx"  # Your VPC ID from Step 2
  subnets:
    public:
      us-east-1a:
        id: "subnet-xxxxx"  # Public Subnet 1 ID
      us-east-1b:
        id: "subnet-xxxxx"  # Public Subnet 2 ID

nodeGroups:
  - name: worker-nodes
    instanceType: t3.medium
    desiredCapacity: 3
    minSize: 2
    maxSize: 5
    volumeSize: 100
    ssh:
      allow: true
      publicKeyName: my-key-pair  # Create this first
    iam:
      withAddonPolicies:
        imageBuilder: true
        autoScaler: true
        ebs: true
        efs: true
        albIngress: true
        cloudWatch: true
```

### 3.2 Create the EKS Cluster

```bash
# Create SSH key pair (if not exists)
aws ec2 create-key-pair --key-name my-key-pair --query 'KeyMaterial' --output text > my-key-pair.pem
chmod 400 my-key-pair.pem

# Create EKS cluster (takes 15-20 minutes)
eksctl create cluster -f eks-cluster-config.yaml

# Verify cluster
kubectl get nodes
```

### 3.3 Install EKS Add-ons

```bash
# Install AWS Load Balancer Controller
eksctl utils associate-iam-oidc-provider --cluster=cicd-cluster --approve

curl -o iam_policy.json https://raw.githubusercontent.com/kubernetes-sigs/aws-load-balancer-controller/v2.6.0/docs/install/iam_policy.json

aws iam create-policy \
  --policy-name AWSLoadBalancerControllerIAMPolicy \
  --policy-document file://iam_policy.json

eksctl create iamserviceaccount \
  --cluster=cicd-cluster \
  --namespace=kube-system \
  --name=aws-load-balancer-controller \
  --attach-policy-arn=arn:aws:iam::<ACCOUNT_ID>:policy/AWSLoadBalancerControllerIAMPolicy \
  --override-existing-serviceaccounts \
  --approve

helm repo add eks https://aws.github.io/eks-charts
helm repo update

helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=cicd-cluster \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller
```

## 🔧 Step 4: Jenkins Installation on EKS

### 4.1 Create Jenkins Namespace and Storage

```bash
# Create namespace
kubectl create namespace jenkins

# Create EBS storage class
cat <<EOF | kubectl apply -f -
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: jenkins-storage
provisioner: ebs.csi.aws.com
volumeBindingMode: WaitForFirstConsumer
parameters:
  type: gp3
EOF

# Create PVC for Jenkins
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: jenkins-pvc
  namespace: jenkins
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: jenkins-storage
  resources:
    requests:
      storage: 50Gi
EOF
```

### 4.2 Install Jenkins using Helm

```bash
# Add Jenkins repo
helm repo add jenkins https://charts.jenkins.io
helm repo update

# Create values file
cat > jenkins-values-aws.yaml <<EOF
controller:
  adminPassword: "ChangeMeNow123!"
  serviceType: LoadBalancer
  serviceAnnotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "nlb"
  installPlugins:
    - kubernetes:latest
    - workflow-aggregator:latest
    - git:latest
    - configuration-as-code:latest
    - docker-workflow:latest
    - amazon-ecr:latest
    - pipeline-aws:latest
  resources:
    requests:
      cpu: "1000m"
      memory: "2Gi"
    limits:
      cpu: "2000m"
      memory: "4Gi"
  javaOpts: "-Xmx2g"
  
persistence:
  enabled: true
  existingClaim: jenkins-pvc
  
agent:
  enabled: true
  resources:
    requests:
      cpu: "500m"
      memory: "512Mi"
    limits:
      cpu: "1000m"
      memory: "1Gi"

serviceAccount:
  create: true
  name: jenkins
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::<ACCOUNT_ID>:role/jenkins-role

rbac:
  create: true
EOF

# Install Jenkins
helm install jenkins jenkins/jenkins \
  --namespace jenkins \
  --values jenkins-values-aws.yaml

# Get Jenkins URL (wait 2-3 minutes for LB)
kubectl get svc jenkins -n jenkins
```

## 🐳 Step 5: ECR (Container Registry) Setup

### 5.1 Create ECR Repositories

```bash
# Create repository for each microservice
aws ecr create-repository --repository-name cicd/app-frontend --region us-east-1
aws ecr create-repository --repository-name cicd/app-backend --region us-east-1
aws ecr create-repository --repository-name cicd/app-database --region us-east-1

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
```

### 5.2 Configure Jenkins for ECR

```bash
# Create IAM policy for ECR access
cat > ecr-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage",
        "ecr:PutImage",
        "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload"
      ],
      "Resource": "*"
    }
  ]
}
EOF

aws iam create-policy \
  --policy-name ECRAccessPolicy \
  --policy-document file://ecr-policy.json

# Attach to Jenkins service account role
aws iam attach-role-policy \
  --role-name jenkins-role \
  --policy-arn arn:aws:iam::<ACCOUNT_ID>:policy/ECRAccessPolicy
```

## 🔄 Step 6: Pipeline Configuration

### 6.1 Update Jenkinsfile for AWS

Update the environment variables in your Jenkinsfile:
```groovy
environment {
    // AWS Configuration
    AWS_REGION = 'us-east-1'
    AWS_ACCOUNT_ID = credentials('aws-account-id')
    ECR_REGISTRY = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
    
    // Use ECR instead of Docker Hub
    DOCKER_REGISTRY = "${ECR_REGISTRY}"
    DOCKER_REGISTRY_URL = "https://${ECR_REGISTRY}"
    
    // EKS Configuration
    EKS_CLUSTER_NAME = 'cicd-cluster'
    K8S_NAMESPACE = "${env.BRANCH_NAME == 'main' ? 'production' : env.BRANCH_NAME}"
}
```

### 6.2 Configure GitHub Webhook

1. **In GitHub Repository:**
   - Go to Settings → Webhooks
   - Add webhook:
     - Payload URL: `http://<JENKINS_LB_URL>/github-webhook/`
     - Content type: `application/json`
     - Secret: Create a secret token
     - Events: Push, Pull Request

2. **In Jenkins:**
   - Install GitHub plugin
   - Configure GitHub server in Manage Jenkins → Configure System
   - Add GitHub credentials

## 📊 Step 7: Monitoring Setup

### 7.1 Install Prometheus and Grafana

```bash
# Add Prometheus repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install Prometheus
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --set prometheus.service.type=LoadBalancer \
  --set grafana.service.type=LoadBalancer \
  --set grafana.adminPassword=admin123

# Get Grafana URL
kubectl get svc -n monitoring
```

### 7.2 Configure CloudWatch Integration

```bash
# Install CloudWatch agent
kubectl apply -f https://raw.githubusercontent.com/aws-samples/amazon-cloudwatch-container-insights/latest/k8s-deployment-manifest-templates/deployment-mode/daemonset/container-insights-monitoring/cloudwatch-namespace.yaml

kubectl apply -f https://raw.githubusercontent.com/aws-samples/amazon-cloudwatch-container-insights/latest/k8s-deployment-manifest-templates/deployment-mode/daemonset/container-insights-monitoring/cwagent-configmap.yaml
```

## 🔒 Step 8: Security Configuration

### 8.1 Enable Secrets Manager

```bash
# Create secret for database credentials
aws secretsmanager create-secret \
  --name cicd/database \
  --secret-string '{"username":"admin","password":"SecurePassword123!"}'

# Create IAM policy for Secrets Manager
cat > secrets-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue",
        "secretsmanager:DescribeSecret"
      ],
      "Resource": "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:cicd/*"
    }
  ]
}
EOF

aws iam create-policy \
  --policy-name SecretsAccessPolicy \
  --policy-document file://secrets-policy.json
```

### 8.2 Configure Network Policies

```bash
kubectl apply -f kubernetes-templates/namespace.yaml
kubectl apply -f kubernetes-templates/secret.yaml
```

## 💰 Step 9: Cost Optimization

### 9.1 Enable Cluster Autoscaler

```bash
# Apply autoscaler
kubectl apply -f https://raw.githubusercontent.com/kubernetes/autoscaler/master/cluster-autoscaler/cloudprovider/aws/examples/cluster-autoscaler-autodiscover.yaml

kubectl -n kube-system annotate deployment.apps/cluster-autoscaler cluster-autoscaler.kubernetes.io/safe-to-evict="false"

# Edit deployment to add cluster name
kubectl -n kube-system edit deployment.apps/cluster-autoscaler
# Add: --node-group-auto-discovery=asg:tag=k8s.io/cluster-autoscaler/enabled,k8s.io/cluster-autoscaler/cicd-cluster
```

### 9.2 Set Up Spot Instances

```yaml
# Add to eks-cluster-config.yaml
nodeGroups:
  - name: spot-nodes
    instancesDistribution:
      instanceTypes: ["t3.medium", "t3a.medium"]
      onDemandPercentageAboveBaseCapacity: 0
      spotInstancePools: 2
    desiredCapacity: 2
    minSize: 1
    maxSize: 4
```

## 🐛 Step 10: Troubleshooting

### Common Issues and Solutions

#### Issue 1: Jenkins can't connect to EKS
```bash
# Update kubeconfig
aws eks update-kubeconfig --name cicd-cluster --region us-east-1

# Test connection
kubectl get nodes
```

#### Issue 2: ECR login fails
```bash
# Get new token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
```

#### Issue 3: LoadBalancer not getting IP
```bash
# Check AWS Load Balancer Controller
kubectl get deployment -n kube-system aws-load-balancer-controller
kubectl logs -n kube-system deployment/aws-load-balancer-controller
```

## 📋 Step 11: Validation Checklist

Run these commands to verify everything is working:

```bash
# ✅ Check EKS cluster
kubectl get nodes
kubectl get pods --all-namespaces

# ✅ Check Jenkins
kubectl get svc jenkins -n jenkins
curl http://<JENKINS_LB_URL>:8080

# ✅ Check ECR
aws ecr describe-repositories

# ✅ Check monitoring
kubectl get pods -n monitoring

# ✅ Test pipeline
# Push code to GitHub and verify pipeline triggers
```

## 🎯 Complete AWS Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         AWS Cloud                            │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                    VPC (10.0.0.0/16)                 │   │
│  │                                                      │   │
│  │  ┌──────────────┐        ┌──────────────────────┐  │   │
│  │  │   Internet   │        │    EKS Cluster       │  │   │
│  │  │   Gateway    │        │                      │  │   │
│  │  └──────┬───────┘        │  ┌────────────────┐  │  │   │
│  │         │                 │  │    Jenkins     │  │  │   │
│  │  ┌──────▼───────┐        │  └────────────────┘  │  │   │
│  │  │     ALB      │        │                      │  │   │
│  │  └──────┬───────┘        │  ┌────────────────┐  │  │   │
│  │         │                 │  │  Applications  │  │  │   │
│  │  ┌──────▼───────┐        │  └────────────────┘  │  │   │
│  │  │   Public     │        │                      │  │   │
│  │  │   Subnets    │◄───────┤  ┌────────────────┐  │  │   │
│  │  └──────────────┘        │  │   Monitoring   │  │  │   │
│  │                           │  └────────────────┘  │  │   │
│  │                           └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌─────────────┐              │
│  │   ECR    │  │    S3    │  │  CloudWatch │              │
│  └──────────┘  └──────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Next Steps

1. **Set up environments**: Create separate namespaces for dev, staging, prod
2. **Configure backups**: Enable EBS snapshots and database backups
3. **Set up disaster recovery**: Multi-region setup if needed
4. **Implement GitOps**: Add ArgoCD for declarative deployments
5. **Add observability**: Integrate with AWS X-Ray for distributed tracing

## 💡 Best Practices

1. **Use IAM roles** instead of access keys
2. **Enable MFA** for AWS console access
3. **Rotate secrets** regularly using Secrets Manager
4. **Use private subnets** for databases
5. **Enable VPC Flow Logs** for network monitoring
6. **Set up budget alerts** in AWS Billing
7. **Use tags** for resource organization and cost tracking

## 📞 Support Resources

- **AWS Support**: https://console.aws.amazon.com/support
- **EKS Documentation**: https://docs.aws.amazon.com/eks/
- **Jenkins on AWS**: https://aws.amazon.com/getting-started/hands-on/setup-jenkins-build-server/
- **AWS Community**: https://repost.aws/

---

**Your AWS CI/CD Pipeline is ready for production deployment!** 🎉 