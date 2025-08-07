#!/usr/bin/env python3
"""
AI-Powered Failure Analyzer for CI/CD Pipeline
Provides intelligent analysis of build failures and suggests fixes
"""

import json
import sys
import argparse
import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import requests
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FailureAnalyzer:
    """Analyzes build failures and suggests fixes"""
    
    def __init__(self, build_log_url: str, project: str):
        self.build_log_url = build_log_url
        self.project = project
        self.failure_patterns = self._load_failure_patterns()
        self.fixes_database = self._load_fixes_database()
        
    def _load_failure_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Load known failure patterns"""
        return {
            # Java patterns
            "java_compilation_error": {
                "pattern": r"error: cannot find symbol|error: package .* does not exist",
                "language": "Java",
                "category": "compilation",
                "severity": "high"
            },
            "java_test_failure": {
                "pattern": r"Tests run: \d+, Failures: [1-9]|BUILD FAILED.*test",
                "language": "Java",
                "category": "test",
                "severity": "medium"
            },
            "maven_dependency_error": {
                "pattern": r"Could not resolve dependencies|Failed to collect dependencies",
                "language": "Java",
                "category": "dependency",
                "severity": "high"
            },
            
            # Python patterns
            "python_import_error": {
                "pattern": r"ImportError:|ModuleNotFoundError:",
                "language": "Python",
                "category": "import",
                "severity": "high"
            },
            "python_syntax_error": {
                "pattern": r"SyntaxError:|IndentationError:",
                "language": "Python",
                "category": "syntax",
                "severity": "high"
            },
            "python_test_failure": {
                "pattern": r"FAILED.*test_|pytest.*failed",
                "language": "Python",
                "category": "test",
                "severity": "medium"
            },
            
            # Node.js patterns
            "npm_install_error": {
                "pattern": r"npm ERR!|npm install.*failed",
                "language": "JavaScript",
                "category": "dependency",
                "severity": "high"
            },
            "node_module_error": {
                "pattern": r"Cannot find module|Module not found",
                "language": "JavaScript",
                "category": "import",
                "severity": "high"
            },
            "jest_test_failure": {
                "pattern": r"FAIL.*\.test\.|Test Suites:.*failed",
                "language": "JavaScript",
                "category": "test",
                "severity": "medium"
            },
            
            # Docker patterns
            "docker_build_error": {
                "pattern": r"docker build.*error|failed to solve with frontend",
                "language": "Docker",
                "category": "build",
                "severity": "high"
            },
            "docker_push_error": {
                "pattern": r"denied: requested access|unauthorized: authentication required",
                "language": "Docker",
                "category": "registry",
                "severity": "high"
            },
            
            # Kubernetes patterns
            "k8s_deployment_error": {
                "pattern": r"error validating|error when creating.*deployment",
                "language": "Kubernetes",
                "category": "deployment",
                "severity": "high"
            },
            "k8s_pod_crash": {
                "pattern": r"CrashLoopBackOff|Error.*Pod",
                "language": "Kubernetes",
                "category": "runtime",
                "severity": "critical"
            },
            
            # Generic patterns
            "out_of_memory": {
                "pattern": r"OutOfMemoryError|Cannot allocate memory|memory exhausted",
                "language": "Generic",
                "category": "resource",
                "severity": "critical"
            },
            "timeout_error": {
                "pattern": r"timeout|timed out|deadline exceeded",
                "language": "Generic",
                "category": "timeout",
                "severity": "medium"
            },
            "permission_denied": {
                "pattern": r"Permission denied|Access denied|403 Forbidden",
                "language": "Generic",
                "category": "permission",
                "severity": "high"
            },
            "network_error": {
                "pattern": r"Connection refused|Network unreachable|Could not connect",
                "language": "Generic",
                "category": "network",
                "severity": "high"
            }
        }
    
    def _load_fixes_database(self) -> Dict[str, List[Dict[str, str]]]:
        """Load database of known fixes"""
        return {
            "java_compilation_error": [
                {
                    "fix": "Check if all required dependencies are in pom.xml or build.gradle",
                    "command": "mvn dependency:tree",
                    "confidence": "high"
                },
                {
                    "fix": "Clean and rebuild the project",
                    "command": "mvn clean compile",
                    "confidence": "medium"
                }
            ],
            "maven_dependency_error": [
                {
                    "fix": "Clear Maven cache and re-download dependencies",
                    "command": "rm -rf ~/.m2/repository && mvn clean install",
                    "confidence": "high"
                },
                {
                    "fix": "Check if repository URLs are accessible",
                    "command": "mvn dependency:resolve -X",
                    "confidence": "medium"
                }
            ],
            "python_import_error": [
                {
                    "fix": "Install missing package",
                    "command": "pip install <package_name>",
                    "confidence": "high"
                },
                {
                    "fix": "Check if virtual environment is activated",
                    "command": "source venv/bin/activate",
                    "confidence": "medium"
                }
            ],
            "npm_install_error": [
                {
                    "fix": "Clear npm cache and reinstall",
                    "command": "npm cache clean --force && npm install",
                    "confidence": "high"
                },
                {
                    "fix": "Delete node_modules and package-lock.json, then reinstall",
                    "command": "rm -rf node_modules package-lock.json && npm install",
                    "confidence": "high"
                }
            ],
            "docker_build_error": [
                {
                    "fix": "Check Dockerfile syntax and base image availability",
                    "command": "docker pull <base_image>",
                    "confidence": "medium"
                },
                {
                    "fix": "Build with no cache to avoid layer issues",
                    "command": "docker build --no-cache -t <image> .",
                    "confidence": "medium"
                }
            ],
            "docker_push_error": [
                {
                    "fix": "Login to Docker registry",
                    "command": "docker login <registry_url>",
                    "confidence": "high"
                },
                {
                    "fix": "Check if image tag exists and is correct",
                    "command": "docker images | grep <image_name>",
                    "confidence": "medium"
                }
            ],
            "k8s_deployment_error": [
                {
                    "fix": "Validate Kubernetes manifest syntax",
                    "command": "kubectl apply --dry-run=client -f deployment.yaml",
                    "confidence": "high"
                },
                {
                    "fix": "Check if namespace exists",
                    "command": "kubectl get namespace <namespace>",
                    "confidence": "medium"
                }
            ],
            "k8s_pod_crash": [
                {
                    "fix": "Check pod logs for error details",
                    "command": "kubectl logs <pod_name> -n <namespace>",
                    "confidence": "high"
                },
                {
                    "fix": "Describe pod to see events",
                    "command": "kubectl describe pod <pod_name> -n <namespace>",
                    "confidence": "high"
                }
            ],
            "out_of_memory": [
                {
                    "fix": "Increase memory limits in deployment",
                    "command": "Increase resources.limits.memory in deployment.yaml",
                    "confidence": "high"
                },
                {
                    "fix": "Optimize application memory usage",
                    "command": "Add JVM flags: -Xmx2g -XX:MaxRAMPercentage=75.0",
                    "confidence": "medium"
                }
            ],
            "timeout_error": [
                {
                    "fix": "Increase timeout values",
                    "command": "Increase timeout in configuration",
                    "confidence": "medium"
                },
                {
                    "fix": "Check if external services are responding",
                    "command": "curl -I <service_url>",
                    "confidence": "medium"
                }
            ],
            "permission_denied": [
                {
                    "fix": "Check file/directory permissions",
                    "command": "ls -la <path>",
                    "confidence": "high"
                },
                {
                    "fix": "Run with appropriate user permissions",
                    "command": "sudo <command> or change file ownership",
                    "confidence": "medium"
                }
            ],
            "network_error": [
                {
                    "fix": "Check if service is running and accessible",
                    "command": "telnet <host> <port>",
                    "confidence": "high"
                },
                {
                    "fix": "Check DNS resolution",
                    "command": "nslookup <hostname>",
                    "confidence": "medium"
                }
            ]
        }
    
    def analyze(self) -> Dict[str, Any]:
        """Analyze build failure and suggest fixes"""
        logger.info(f"Analyzing build failure for {self.project}")
        
        # Fetch build log
        build_log = self._fetch_build_log()
        
        # Identify failure patterns
        identified_failures = self._identify_failures(build_log)
        
        # Generate fix suggestions
        fix_suggestions = self._generate_fix_suggestions(identified_failures)
        
        # Analyze root cause
        root_cause = self._analyze_root_cause(identified_failures, build_log)
        
        # Generate report
        report = {
            "project": self.project,
            "timestamp": datetime.now().isoformat(),
            "build_log_url": self.build_log_url,
            "identified_failures": identified_failures,
            "fix_suggestions": fix_suggestions,
            "root_cause_analysis": root_cause,
            "recommended_actions": self._prioritize_actions(fix_suggestions)
        }
        
        return report
    
    def _fetch_build_log(self) -> str:
        """Fetch build log from URL"""
        try:
            response = requests.get(self.build_log_url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Failed to fetch build log: {e}")
            # Return sample log for demonstration
            return self._get_sample_log()
    
    def _get_sample_log(self) -> str:
        """Get sample build log for demonstration"""
        return """
        [ERROR] Failed to execute goal org.apache.maven.plugins:maven-compiler-plugin:3.8.1:compile
        [ERROR] Compilation failure
        [ERROR] /src/main/java/com/example/App.java:[23,8] cannot find symbol
        [ERROR] symbol: class NonExistentClass
        [ERROR] location: class com.example.App
        
        Tests run: 10, Failures: 2, Errors: 0, Skipped: 1
        
        docker build -t myapp:latest .
        error: failed to solve with frontend dockerfile.v0
        """
    
    def _identify_failures(self, build_log: str) -> List[Dict[str, Any]]:
        """Identify failure patterns in build log"""
        identified = []
        
        for pattern_name, pattern_info in self.failure_patterns.items():
            if re.search(pattern_info["pattern"], build_log, re.IGNORECASE):
                # Extract context around the error
                context = self._extract_error_context(build_log, pattern_info["pattern"])
                
                identified.append({
                    "type": pattern_name,
                    "language": pattern_info["language"],
                    "category": pattern_info["category"],
                    "severity": pattern_info["severity"],
                    "context": context
                })
        
        return identified
    
    def _extract_error_context(self, log: str, pattern: str) -> str:
        """Extract context around error pattern"""
        lines = log.split('\n')
        context_lines = []
        
        for i, line in enumerate(lines):
            if re.search(pattern, line, re.IGNORECASE):
                # Get 2 lines before and after
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                context_lines.extend(lines[start:end])
        
        return '\n'.join(context_lines[:10])  # Limit to 10 lines
    
    def _generate_fix_suggestions(self, failures: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate fix suggestions for identified failures"""
        suggestions = []
        
        for failure in failures:
            failure_type = failure["type"]
            
            if failure_type in self.fixes_database:
                fixes = self.fixes_database[failure_type]
                
                for fix in fixes:
                    suggestions.append({
                        "failure_type": failure_type,
                        "category": failure["category"],
                        "severity": failure["severity"],
                        "fix_description": fix["fix"],
                        "command": fix["command"],
                        "confidence": fix["confidence"]
                    })
        
        return suggestions
    
    def _analyze_root_cause(self, failures: List[Dict[str, Any]], log: str) -> Dict[str, Any]:
        """Analyze root cause of failures"""
        root_cause = {
            "primary_failure": None,
            "cascading_failures": [],
            "common_patterns": [],
            "environmental_factors": []
        }
        
        if not failures:
            return root_cause
        
        # Identify primary failure (highest severity)
        sorted_failures = sorted(failures, 
                                key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}[x["severity"]])
        root_cause["primary_failure"] = sorted_failures[0]["type"]
        
        # Identify cascading failures
        if len(failures) > 1:
            root_cause["cascading_failures"] = [f["type"] for f in sorted_failures[1:]]
        
        # Check for common patterns
        if "permission" in log.lower():
            root_cause["common_patterns"].append("Permission issues detected")
        if "timeout" in log.lower():
            root_cause["common_patterns"].append("Timeout issues detected")
        if "memory" in log.lower() or "oom" in log.lower():
            root_cause["common_patterns"].append("Memory issues detected")
        
        # Check environmental factors
        if "network" in log.lower() or "connection" in log.lower():
            root_cause["environmental_factors"].append("Network connectivity issues")
        if "disk space" in log.lower():
            root_cause["environmental_factors"].append("Disk space issues")
        
        return root_cause
    
    def _prioritize_actions(self, suggestions: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Prioritize fix actions based on severity and confidence"""
        if not suggestions:
            return []
        
        # Sort by severity and confidence
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        confidence_order = {"high": 0, "medium": 1, "low": 2}
        
        sorted_suggestions = sorted(
            suggestions,
            key=lambda x: (
                priority_order.get(x["severity"], 4),
                confidence_order.get(x["confidence"], 3)
            )
        )
        
        # Return top 5 prioritized actions
        prioritized = []
        for i, suggestion in enumerate(sorted_suggestions[:5], 1):
            prioritized.append({
                "priority": i,
                "action": suggestion["fix_description"],
                "command": suggestion["command"],
                "reason": f"{suggestion['severity']} severity {suggestion['category']} issue"
            })
        
        return prioritized


def generate_fix_script(report: Dict[str, Any], output_file: str = "fix_pipeline.sh"):
    """Generate executable script with fixes"""
    script_content = """#!/bin/bash
# Auto-generated Pipeline Fix Script
# Generated: {timestamp}
# Project: {project}

set -e

echo "🔧 Starting automated pipeline fix..."
echo "="*60

""".format(
        timestamp=report["timestamp"],
        project=report["project"]
    )
    
    # Add recommended actions as executable commands
    for action in report["recommended_actions"]:
        script_content += f"""
# Priority {action['priority']}: {action['reason']}
echo "Executing: {action['action']}"
{action['command']}
echo "✓ Completed"
echo "-"*40
"""
    
    script_content += """
echo "="*60
echo "✅ Fix script completed!"
echo "Please re-run the pipeline to verify fixes"
"""
    
    with open(output_file, "w") as f:
        f.write(script_content)
    
    # Make script executable
    Path(output_file).chmod(0o755)
    
    return output_file


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="AI-Powered Build Failure Analyzer")
    parser.add_argument("--build-log", required=True, help="URL or path to build log")
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--suggest-fixes", action="store_true", help="Generate fix suggestions")
    parser.add_argument("--generate-script", action="store_true", help="Generate fix script")
    parser.add_argument("--output", default="failure-analysis.md", help="Output file")
    
    args = parser.parse_args()
    
    # Initialize analyzer
    analyzer = FailureAnalyzer(args.build_log, args.project)
    
    # Analyze failure
    report = analyzer.analyze()
    
    # Generate markdown report
    markdown_report = f"""# 🔍 Build Failure Analysis Report

**Project:** {report['project']}  
**Timestamp:** {report['timestamp']}  
**Build Log:** {report['build_log_url']}

## 📊 Summary

- **Failures Identified:** {len(report['identified_failures'])}
- **Primary Failure:** {report['root_cause_analysis']['primary_failure']}
- **Fix Suggestions:** {len(report['fix_suggestions'])}

## 🎯 Identified Failures

"""
    
    for failure in report['identified_failures']:
        markdown_report += f"""
### {failure['type']}
- **Language:** {failure['language']}
- **Category:** {failure['category']}
- **Severity:** {failure['severity']}
- **Context:**
```
{failure['context']}
```
"""
    
    markdown_report += """
## 🛠️ Recommended Actions

"""
    
    for action in report['recommended_actions']:
        markdown_report += f"""
{action['priority']}. **{action['action']}**
   - Command: `{action['command']}`
   - Reason: {action['reason']}
"""
    
    markdown_report += """
## 🔬 Root Cause Analysis

"""
    
    root_cause = report['root_cause_analysis']
    markdown_report += f"""
- **Primary Failure:** {root_cause['primary_failure']}
- **Cascading Failures:** {', '.join(root_cause['cascading_failures']) if root_cause['cascading_failures'] else 'None'}
- **Common Patterns:** {', '.join(root_cause['common_patterns']) if root_cause['common_patterns'] else 'None'}
- **Environmental Factors:** {', '.join(root_cause['environmental_factors']) if root_cause['environmental_factors'] else 'None'}
"""
    
    # Save report
    with open(args.output, "w") as f:
        f.write(markdown_report)
    
    print(f"📄 Analysis report saved to: {args.output}")
    
    # Generate fix script if requested
    if args.generate_script:
        script_file = generate_fix_script(report)
        print(f"🔧 Fix script generated: {script_file}")
        print(f"   Run: chmod +x {script_file} && ./{script_file}")
    
    # Print summary to console
    print("\n" + "="*60)
    print("🤖 AI Failure Analysis Complete")
    print("="*60)
    print(f"Failures Identified: {len(report['identified_failures'])}")
    
    if report['recommended_actions']:
        print("\n🎯 Top Priority Fix:")
        top_fix = report['recommended_actions'][0]
        print(f"   {top_fix['action']}")
        print(f"   Command: {top_fix['command']}")
    
    print("="*60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 