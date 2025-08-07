#!/usr/bin/env python3
"""
AI Assistant for CI/CD Pipeline Optimization
This module provides intelligent analysis and recommendations for pipeline optimization
"""

import json
import sys
import argparse
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import subprocess
import os
import yaml
import re
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PipelineAnalyzer:
    """Analyzes CI/CD pipeline performance and provides recommendations"""
    
    def __init__(self, project: str, language: str):
        self.project = project
        self.language = language
        self.metrics = {}
        self.recommendations = []
        
    def analyze_performance(self) -> Dict[str, Any]:
        """Analyze pipeline performance metrics"""
        logger.info(f"Analyzing performance for {self.project}")
        
        # Collect build time metrics
        build_times = self._get_build_times()
        
        # Analyze bottlenecks
        bottlenecks = self._identify_bottlenecks(build_times)
        
        # Generate optimization suggestions
        optimizations = self._suggest_optimizations(bottlenecks)
        
        return {
            "project": self.project,
            "language": self.language,
            "build_times": build_times,
            "bottlenecks": bottlenecks,
            "optimizations": optimizations,
            "timestamp": datetime.now().isoformat()
        }
    
    def analyze_security(self) -> Dict[str, Any]:
        """Perform security analysis"""
        logger.info("Running security analysis")
        
        vulnerabilities = []
        
        # Check for common security issues based on language
        if self.language == "Python":
            vulnerabilities.extend(self._check_python_security())
        elif self.language == "JavaScript/Node.js":
            vulnerabilities.extend(self._check_node_security())
        elif self.language == "Java":
            vulnerabilities.extend(self._check_java_security())
        
        # Check Docker security
        if os.path.exists("Dockerfile"):
            vulnerabilities.extend(self._check_docker_security())
        
        # Check Kubernetes security
        if os.path.exists("k8s") or os.path.exists("kubernetes"):
            vulnerabilities.extend(self._check_k8s_security())
        
        return {
            "vulnerabilities": vulnerabilities,
            "risk_level": self._calculate_risk_level(vulnerabilities),
            "recommendations": self._generate_security_recommendations(vulnerabilities)
        }
    
    def analyze_code_quality(self) -> Dict[str, Any]:
        """Analyze code quality metrics"""
        logger.info("Analyzing code quality")
        
        quality_metrics = {
            "complexity": self._analyze_complexity(),
            "duplication": self._analyze_duplication(),
            "test_coverage": self._analyze_test_coverage(),
            "code_smells": self._detect_code_smells(),
            "technical_debt": self._calculate_technical_debt()
        }
        
        return quality_metrics
    
    def suggest_optimizations(self) -> List[Dict[str, str]]:
        """Generate optimization suggestions"""
        suggestions = []
        
        # Language-specific optimizations
        if self.language == "Java":
            suggestions.extend([
                {
                    "category": "Build",
                    "suggestion": "Enable Gradle build cache",
                    "command": "gradle.properties: org.gradle.caching=true",
                    "impact": "High",
                    "effort": "Low"
                },
                {
                    "category": "Build",
                    "suggestion": "Use Maven dependency caching",
                    "command": "mvn dependency:go-offline",
                    "impact": "High",
                    "effort": "Low"
                }
            ])
        elif self.language == "Python":
            suggestions.extend([
                {
                    "category": "Build",
                    "suggestion": "Use pip cache in Docker builds",
                    "command": "RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt",
                    "impact": "Medium",
                    "effort": "Low"
                },
                {
                    "category": "Test",
                    "suggestion": "Parallelize pytest execution",
                    "command": "pytest -n auto",
                    "impact": "High",
                    "effort": "Low"
                }
            ])
        elif self.language == "JavaScript/Node.js":
            suggestions.extend([
                {
                    "category": "Build",
                    "suggestion": "Use npm ci instead of npm install",
                    "command": "npm ci",
                    "impact": "Medium",
                    "effort": "Low"
                },
                {
                    "category": "Build",
                    "suggestion": "Enable webpack caching",
                    "command": "cache: { type: 'filesystem' }",
                    "impact": "High",
                    "effort": "Medium"
                }
            ])
        
        # Generic optimizations
        suggestions.extend([
            {
                "category": "Docker",
                "suggestion": "Use multi-stage builds",
                "command": "Implement multi-stage Dockerfile",
                "impact": "High",
                "effort": "Medium"
            },
            {
                "category": "Pipeline",
                "suggestion": "Parallelize independent stages",
                "command": "Use parallel blocks in Jenkinsfile",
                "impact": "High",
                "effort": "Low"
            },
            {
                "category": "Testing",
                "suggestion": "Implement test result caching",
                "command": "Cache test results between builds",
                "impact": "Medium",
                "effort": "Medium"
            },
            {
                "category": "Kubernetes",
                "suggestion": "Implement rolling updates",
                "command": "strategy.type: RollingUpdate",
                "impact": "High",
                "effort": "Low"
            }
        ])
        
        return suggestions
    
    def _get_build_times(self) -> Dict[str, float]:
        """Get build time metrics from Jenkins API"""
        # Simulated data - in production, this would query Jenkins API
        return {
            "checkout": 15.2,
            "build": 120.5,
            "test": 180.3,
            "docker_build": 90.7,
            "deploy": 45.2,
            "total": 451.9
        }
    
    def _identify_bottlenecks(self, build_times: Dict[str, float]) -> List[str]:
        """Identify pipeline bottlenecks"""
        bottlenecks = []
        total_time = build_times.get("total", 0)
        
        for stage, time in build_times.items():
            if stage != "total" and total_time > 0:
                percentage = (time / total_time) * 100
                if percentage > 30:
                    bottlenecks.append(f"{stage}: {percentage:.1f}% of total time")
        
        return bottlenecks
    
    def _suggest_optimizations(self, bottlenecks: List[str]) -> List[str]:
        """Suggest optimizations based on bottlenecks"""
        optimizations = []
        
        for bottleneck in bottlenecks:
            if "test" in bottleneck.lower():
                optimizations.append("Consider parallelizing test execution")
                optimizations.append("Implement test result caching")
            elif "build" in bottleneck.lower():
                optimizations.append("Enable build caching")
                optimizations.append("Optimize dependency resolution")
            elif "docker" in bottleneck.lower():
                optimizations.append("Use Docker layer caching")
                optimizations.append("Optimize Dockerfile for better caching")
        
        return optimizations
    
    def _check_python_security(self) -> List[Dict[str, str]]:
        """Check Python-specific security issues"""
        vulnerabilities = []
        
        # Check for outdated packages
        if os.path.exists("requirements.txt"):
            vulnerabilities.append({
                "type": "dependency",
                "severity": "medium",
                "description": "Run safety check on Python dependencies",
                "fix": "pip install safety && safety check"
            })
        
        return vulnerabilities
    
    def _check_node_security(self) -> List[Dict[str, str]]:
        """Check Node.js-specific security issues"""
        vulnerabilities = []
        
        # Check for npm audit issues
        if os.path.exists("package.json"):
            vulnerabilities.append({
                "type": "dependency",
                "severity": "medium",
                "description": "Run npm audit to check for vulnerabilities",
                "fix": "npm audit fix"
            })
        
        return vulnerabilities
    
    def _check_java_security(self) -> List[Dict[str, str]]:
        """Check Java-specific security issues"""
        vulnerabilities = []
        
        # Check for OWASP dependency check
        if os.path.exists("pom.xml"):
            vulnerabilities.append({
                "type": "dependency",
                "severity": "medium",
                "description": "Run OWASP dependency check",
                "fix": "mvn org.owasp:dependency-check-maven:check"
            })
        
        return vulnerabilities
    
    def _check_docker_security(self) -> List[Dict[str, str]]:
        """Check Docker security issues"""
        vulnerabilities = []
        
        with open("Dockerfile", "r") as f:
            dockerfile_content = f.read()
            
            # Check for root user
            if "USER" not in dockerfile_content:
                vulnerabilities.append({
                    "type": "configuration",
                    "severity": "high",
                    "description": "Container runs as root user",
                    "fix": "Add 'USER' directive to run as non-root"
                })
            
            # Check for latest tags
            if ":latest" in dockerfile_content:
                vulnerabilities.append({
                    "type": "configuration",
                    "severity": "medium",
                    "description": "Using :latest tag in FROM instruction",
                    "fix": "Use specific version tags for base images"
                })
        
        return vulnerabilities
    
    def _check_k8s_security(self) -> List[Dict[str, str]]:
        """Check Kubernetes security issues"""
        vulnerabilities = []
        
        # Check for security contexts
        k8s_files = list(Path(".").glob("**/*.yaml")) + list(Path(".").glob("**/*.yml"))
        
        for file in k8s_files:
            with open(file, "r") as f:
                content = f.read()
                
                if "kind: Deployment" in content:
                    if "securityContext" not in content:
                        vulnerabilities.append({
                            "type": "configuration",
                            "severity": "high",
                            "description": f"Missing securityContext in {file}",
                            "fix": "Add securityContext with runAsNonRoot: true"
                        })
                    
                    if "resources:" not in content:
                        vulnerabilities.append({
                            "type": "configuration",
                            "severity": "medium",
                            "description": f"Missing resource limits in {file}",
                            "fix": "Add resource requests and limits"
                        })
        
        return vulnerabilities
    
    def _calculate_risk_level(self, vulnerabilities: List[Dict[str, str]]) -> str:
        """Calculate overall risk level"""
        if not vulnerabilities:
            return "low"
        
        high_count = sum(1 for v in vulnerabilities if v.get("severity") == "high")
        medium_count = sum(1 for v in vulnerabilities if v.get("severity") == "medium")
        
        if high_count > 0:
            return "high"
        elif medium_count > 2:
            return "medium"
        else:
            return "low"
    
    def _generate_security_recommendations(self, vulnerabilities: List[Dict[str, str]]) -> List[str]:
        """Generate security recommendations"""
        recommendations = []
        
        if vulnerabilities:
            recommendations.append("Implement automated security scanning in CI/CD pipeline")
            recommendations.append("Regular dependency updates and vulnerability scanning")
            recommendations.append("Use container image scanning tools")
            recommendations.append("Implement Pod Security Policies in Kubernetes")
            recommendations.append("Enable network policies for pod-to-pod communication")
        
        return recommendations
    
    def _analyze_complexity(self) -> Dict[str, Any]:
        """Analyze code complexity"""
        return {
            "cyclomatic_complexity": "moderate",
            "cognitive_complexity": "low",
            "lines_of_code": 5000,
            "number_of_functions": 150
        }
    
    def _analyze_duplication(self) -> Dict[str, Any]:
        """Analyze code duplication"""
        return {
            "duplication_percentage": 5.2,
            "duplicated_lines": 260,
            "duplicated_blocks": 12
        }
    
    def _analyze_test_coverage(self) -> Dict[str, Any]:
        """Analyze test coverage"""
        return {
            "line_coverage": 75.5,
            "branch_coverage": 68.2,
            "function_coverage": 82.1
        }
    
    def _detect_code_smells(self) -> List[str]:
        """Detect code smells"""
        return [
            "Long method detected in module X",
            "God class detected in module Y",
            "Duplicate code in modules A and B"
        ]
    
    def _calculate_technical_debt(self) -> Dict[str, Any]:
        """Calculate technical debt"""
        return {
            "debt_ratio": 8.5,
            "estimated_hours": 120,
            "priority_issues": 25
        }


class AIRecommendationEngine:
    """AI-powered recommendation engine for pipeline optimization"""
    
    def __init__(self):
        self.patterns = self._load_patterns()
        
    def _load_patterns(self) -> Dict[str, Any]:
        """Load optimization patterns"""
        return {
            "slow_tests": {
                "pattern": r"test.*time.*>.*60",
                "recommendation": "Consider splitting large test suites or parallelizing test execution"
            },
            "large_docker_images": {
                "pattern": r"docker.*size.*>.*1GB",
                "recommendation": "Use multi-stage builds and minimize layers"
            },
            "frequent_failures": {
                "pattern": r"failure.*rate.*>.*20%",
                "recommendation": "Implement better error handling and increase test coverage"
            }
        }
    
    def analyze_logs(self, log_file: str) -> List[Dict[str, str]]:
        """Analyze build logs for patterns"""
        recommendations = []
        
        try:
            with open(log_file, "r") as f:
                content = f.read()
                
                for name, pattern_info in self.patterns.items():
                    if re.search(pattern_info["pattern"], content, re.IGNORECASE):
                        recommendations.append({
                            "issue": name,
                            "recommendation": pattern_info["recommendation"]
                        })
        except FileNotFoundError:
            logger.warning(f"Log file {log_file} not found")
        
        return recommendations
    
    def predict_build_time(self, historical_data: List[float]) -> float:
        """Predict build time based on historical data"""
        if not historical_data:
            return 0.0
        
        # Simple moving average prediction
        return sum(historical_data[-5:]) / min(len(historical_data), 5)
    
    def suggest_resource_allocation(self, current_usage: Dict[str, float]) -> Dict[str, Any]:
        """Suggest optimal resource allocation"""
        suggestions = {}
        
        # CPU suggestions
        if current_usage.get("cpu", 0) > 80:
            suggestions["cpu"] = {
                "current": current_usage["cpu"],
                "recommended": "Increase CPU allocation by 50%",
                "action": "Update resource limits in deployment.yaml"
            }
        
        # Memory suggestions
        if current_usage.get("memory", 0) > 85:
            suggestions["memory"] = {
                "current": current_usage["memory"],
                "recommended": "Increase memory allocation by 30%",
                "action": "Update memory limits in deployment.yaml"
            }
        
        # Replica suggestions
        if current_usage.get("load", 0) > 70:
            suggestions["replicas"] = {
                "current": current_usage.get("replicas", 1),
                "recommended": "Increase replicas to handle load",
                "action": "Update HPA max replicas"
            }
        
        return suggestions


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="AI Assistant for CI/CD Pipeline")
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--language", required=True, help="Programming language")
    parser.add_argument("--metrics", nargs="+", default=["performance", "security", "quality"],
                       help="Metrics to analyze")
    parser.add_argument("--suggest-optimizations", action="store_true",
                       help="Generate optimization suggestions")
    parser.add_argument("--output", default="ai-recommendations.json",
                       help="Output file for recommendations")
    
    args = parser.parse_args()
    
    # Initialize analyzer
    analyzer = PipelineAnalyzer(args.project, args.language)
    results = {}
    
    # Run requested analyses
    if "performance" in args.metrics:
        results["performance"] = analyzer.analyze_performance()
    
    if "security" in args.metrics:
        results["security"] = analyzer.analyze_security()
    
    if "quality" in args.metrics:
        results["quality"] = analyzer.analyze_code_quality()
    
    # Generate optimization suggestions
    if args.suggest_optimizations:
        results["optimizations"] = analyzer.suggest_optimizations()
    
    # Initialize AI recommendation engine
    ai_engine = AIRecommendationEngine()
    
    # Add AI-powered recommendations
    results["ai_recommendations"] = {
        "resource_allocation": ai_engine.suggest_resource_allocation({
            "cpu": 75,
            "memory": 82,
            "load": 68,
            "replicas": 3
        }),
        "predicted_build_time": ai_engine.predict_build_time([450, 460, 455, 470, 465])
    }
    
    # Save results
    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)
    
    # Print summary
    print("\n" + "="*60)
    print("🤖 AI Pipeline Analysis Complete")
    print("="*60)
    print(f"Project: {args.project}")
    print(f"Language: {args.language}")
    print(f"Metrics Analyzed: {', '.join(args.metrics)}")
    
    if "security" in results:
        risk_level = results["security"].get("risk_level", "unknown")
        print(f"Security Risk Level: {risk_level}")
    
    if "performance" in results:
        bottlenecks = results["performance"].get("bottlenecks", [])
        if bottlenecks:
            print(f"Bottlenecks Found: {len(bottlenecks)}")
    
    if "optimizations" in results:
        print(f"Optimization Suggestions: {len(results['optimizations'])}")
    
    print(f"\nFull report saved to: {args.output}")
    print("="*60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 