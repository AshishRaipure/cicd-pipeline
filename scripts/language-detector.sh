#!/bin/bash

# Language Detection Script for CI/CD Pipeline
# This script analyzes the repository to detect the primary programming language
# and associated build tools, package managers, and test frameworks

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_color() {
    color=$1
    message=$2
    echo -e "${color}${message}${NC}"
}

# Initialize detection results
DETECTED_LANGUAGE=""
BUILD_TOOL=""
PACKAGE_MANAGER=""
TEST_FRAMEWORK=""
CONFIDENCE_SCORE=0

# Function to calculate file type statistics
calculate_file_stats() {
    print_color "$BLUE" "📊 Analyzing repository structure..."
    
    # Count files by extension
    declare -A file_counts
    
    while IFS= read -r file; do
        ext="${file##*.}"
        ((file_counts["$ext"]++))
    done < <(find . -type f -name "*.*" ! -path "./.*" ! -path "./node_modules/*" ! -path "./vendor/*" ! -path "./target/*" ! -path "./build/*" 2>/dev/null)
    
    # Print statistics
    print_color "$YELLOW" "File Statistics:"
    for ext in "${!file_counts[@]}"; do
        echo "  .$ext: ${file_counts[$ext]} files"
    done
}

# Java Detection
detect_java() {
    local score=0
    
    if [[ -f "pom.xml" ]]; then
        DETECTED_LANGUAGE="Java"
        BUILD_TOOL="Maven"
        PACKAGE_MANAGER="Maven"
        TEST_FRAMEWORK="JUnit"
        score=$((score + 100))
        print_color "$GREEN" "✓ Found pom.xml - Maven project detected"
    elif [[ -f "build.gradle" ]] || [[ -f "build.gradle.kts" ]]; then
        DETECTED_LANGUAGE="Java"
        BUILD_TOOL="Gradle"
        PACKAGE_MANAGER="Gradle"
        TEST_FRAMEWORK="JUnit"
        score=$((score + 100))
        print_color "$GREEN" "✓ Found build.gradle - Gradle project detected"
    elif [[ -f "build.xml" ]]; then
        DETECTED_LANGUAGE="Java"
        BUILD_TOOL="Ant"
        PACKAGE_MANAGER="Ivy"
        TEST_FRAMEWORK="JUnit"
        score=$((score + 80))
        print_color "$GREEN" "✓ Found build.xml - Ant project detected"
    fi
    
    # Check for Java files
    if [[ -n $(find . -name "*.java" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found Java source files"
    fi
    
    # Check for Spring Boot
    if [[ -f "src/main/resources/application.properties" ]] || [[ -f "src/main/resources/application.yml" ]]; then
        print_color "$BLUE" "  Spring Boot application detected"
    fi
    
    return $score
}

# Python Detection
detect_python() {
    local score=0
    
    if [[ -f "requirements.txt" ]]; then
        DETECTED_LANGUAGE="Python"
        BUILD_TOOL="setuptools"
        PACKAGE_MANAGER="pip"
        TEST_FRAMEWORK="pytest"
        score=$((score + 90))
        print_color "$GREEN" "✓ Found requirements.txt - Python pip project"
    fi
    
    if [[ -f "Pipfile" ]]; then
        DETECTED_LANGUAGE="Python"
        BUILD_TOOL="setuptools"
        PACKAGE_MANAGER="pipenv"
        TEST_FRAMEWORK="pytest"
        score=$((score + 95))
        print_color "$GREEN" "✓ Found Pipfile - Python pipenv project"
    fi
    
    if [[ -f "pyproject.toml" ]]; then
        DETECTED_LANGUAGE="Python"
        BUILD_TOOL="poetry"
        PACKAGE_MANAGER="poetry"
        TEST_FRAMEWORK="pytest"
        score=$((score + 95))
        print_color "$GREEN" "✓ Found pyproject.toml - Python poetry project"
    fi
    
    if [[ -f "setup.py" ]]; then
        DETECTED_LANGUAGE="Python"
        BUILD_TOOL="setuptools"
        score=$((score + 85))
        print_color "$GREEN" "✓ Found setup.py - Python package"
    fi
    
    if [[ -f "conda.yml" ]] || [[ -f "environment.yml" ]]; then
        PACKAGE_MANAGER="conda"
        print_color "$BLUE" "  Conda environment detected"
    fi
    
    # Check for Python files
    if [[ -n $(find . -name "*.py" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found Python source files"
    fi
    
    # Check for Django
    if [[ -f "manage.py" ]]; then
        print_color "$BLUE" "  Django application detected"
        TEST_FRAMEWORK="django.test"
    fi
    
    # Check for Flask
    if grep -q "from flask import" "$(find . -name "*.py" -type f 2>/dev/null | head -1)" 2>/dev/null; then
        print_color "$BLUE" "  Flask application detected"
    fi
    
    return $score
}

# JavaScript/Node.js Detection
detect_javascript() {
    local score=0
    
    if [[ -f "package.json" ]]; then
        DETECTED_LANGUAGE="JavaScript/Node.js"
        TEST_FRAMEWORK="jest"
        score=$((score + 90))
        print_color "$GREEN" "✓ Found package.json - Node.js project"
        
        # Detect package manager
        if [[ -f "yarn.lock" ]]; then
            PACKAGE_MANAGER="yarn"
            BUILD_TOOL="yarn"
            print_color "$BLUE" "  Using Yarn package manager"
        elif [[ -f "pnpm-lock.yaml" ]]; then
            PACKAGE_MANAGER="pnpm"
            BUILD_TOOL="pnpm"
            print_color "$BLUE" "  Using pnpm package manager"
        else
            PACKAGE_MANAGER="npm"
            BUILD_TOOL="npm"
            print_color "$BLUE" "  Using npm package manager"
        fi
        
        # Detect framework
        if [[ -f "package.json" ]]; then
            if grep -q '"react"' package.json 2>/dev/null; then
                print_color "$BLUE" "  React application detected"
                TEST_FRAMEWORK="jest/react-testing-library"
            elif grep -q '"@angular/core"' package.json 2>/dev/null; then
                print_color "$BLUE" "  Angular application detected"
                TEST_FRAMEWORK="karma/jasmine"
            elif grep -q '"vue"' package.json 2>/dev/null; then
                print_color "$BLUE" "  Vue.js application detected"
                TEST_FRAMEWORK="jest/vue-test-utils"
            elif grep -q '"express"' package.json 2>/dev/null; then
                print_color "$BLUE" "  Express.js application detected"
                TEST_FRAMEWORK="mocha/chai"
            elif grep -q '"next"' package.json 2>/dev/null; then
                print_color "$BLUE" "  Next.js application detected"
            fi
        fi
    fi
    
    # Check for TypeScript
    if [[ -f "tsconfig.json" ]]; then
        DETECTED_LANGUAGE="TypeScript"
        print_color "$BLUE" "  TypeScript configuration found"
    fi
    
    # Check for JavaScript files
    if [[ -n $(find . -name "*.js" -o -name "*.jsx" -o -name "*.ts" -o -name "*.tsx" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found JavaScript/TypeScript source files"
    fi
    
    return $score
}

# Go Detection
detect_go() {
    local score=0
    
    if [[ -f "go.mod" ]]; then
        DETECTED_LANGUAGE="Go"
        BUILD_TOOL="go"
        PACKAGE_MANAGER="go mod"
        TEST_FRAMEWORK="go test"
        score=$((score + 100))
        print_color "$GREEN" "✓ Found go.mod - Go module project"
    fi
    
    if [[ -f "Gopkg.toml" ]]; then
        DETECTED_LANGUAGE="Go"
        BUILD_TOOL="go"
        PACKAGE_MANAGER="dep"
        TEST_FRAMEWORK="go test"
        score=$((score + 90))
        print_color "$GREEN" "✓ Found Gopkg.toml - Go dep project"
    fi
    
    # Check for Go files
    if [[ -n $(find . -name "*.go" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found Go source files"
    fi
    
    return $score
}

# Ruby Detection
detect_ruby() {
    local score=0
    
    if [[ -f "Gemfile" ]]; then
        DETECTED_LANGUAGE="Ruby"
        BUILD_TOOL="rake"
        PACKAGE_MANAGER="bundler"
        TEST_FRAMEWORK="rspec"
        score=$((score + 95))
        print_color "$GREEN" "✓ Found Gemfile - Ruby bundler project"
    fi
    
    if [[ -f "Rakefile" ]]; then
        BUILD_TOOL="rake"
        score=$((score + 10))
        print_color "$YELLOW" "  Found Rakefile"
    fi
    
    # Check for Rails
    if [[ -f "config/application.rb" ]] && grep -q "Rails::Application" config/application.rb 2>/dev/null; then
        print_color "$BLUE" "  Ruby on Rails application detected"
        TEST_FRAMEWORK="rspec/minitest"
    fi
    
    # Check for Ruby files
    if [[ -n $(find . -name "*.rb" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found Ruby source files"
    fi
    
    return $score
}

# C/C++ Detection
detect_c() {
    local score=0
    
    if [[ -f "CMakeLists.txt" ]]; then
        DETECTED_LANGUAGE="C/C++"
        BUILD_TOOL="cmake"
        PACKAGE_MANAGER="conan/vcpkg"
        TEST_FRAMEWORK="gtest/catch2"
        score=$((score + 90))
        print_color "$GREEN" "✓ Found CMakeLists.txt - CMake project"
    elif [[ -f "Makefile" ]] || [[ -f "makefile" ]]; then
        # Check if it's actually a C/C++ Makefile
        if [[ -n $(find . -name "*.c" -o -name "*.cpp" -o -name "*.cc" -o -name "*.h" -o -name "*.hpp" -type f 2>/dev/null | head -1) ]]; then
            DETECTED_LANGUAGE="C/C++"
            BUILD_TOOL="make"
            PACKAGE_MANAGER="apt/yum"
            TEST_FRAMEWORK="gtest/unity"
            score=$((score + 80))
            print_color "$GREEN" "✓ Found Makefile with C/C++ sources"
        fi
    fi
    
    if [[ -f "configure.ac" ]] || [[ -f "configure.in" ]]; then
        BUILD_TOOL="autotools"
        score=$((score + 10))
        print_color "$YELLOW" "  Autotools configuration found"
    fi
    
    # Check for C/C++ files
    if [[ -n $(find . -name "*.c" -o -name "*.cpp" -o -name "*.cc" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found C/C++ source files"
    fi
    
    return $score
}

# Rust Detection
detect_rust() {
    local score=0
    
    if [[ -f "Cargo.toml" ]]; then
        DETECTED_LANGUAGE="Rust"
        BUILD_TOOL="cargo"
        PACKAGE_MANAGER="cargo"
        TEST_FRAMEWORK="cargo test"
        score=$((score + 100))
        print_color "$GREEN" "✓ Found Cargo.toml - Rust project"
    fi
    
    # Check for Rust files
    if [[ -n $(find . -name "*.rs" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found Rust source files"
    fi
    
    return $score
}

# PHP Detection
detect_php() {
    local score=0
    
    if [[ -f "composer.json" ]]; then
        DETECTED_LANGUAGE="PHP"
        BUILD_TOOL="composer"
        PACKAGE_MANAGER="composer"
        TEST_FRAMEWORK="phpunit"
        score=$((score + 95))
        print_color "$GREEN" "✓ Found composer.json - PHP Composer project"
    fi
    
    # Check for Laravel
    if [[ -f "artisan" ]]; then
        print_color "$BLUE" "  Laravel application detected"
    fi
    
    # Check for Symfony
    if [[ -f "symfony.lock" ]]; then
        print_color "$BLUE" "  Symfony application detected"
    fi
    
    # Check for PHP files
    if [[ -n $(find . -name "*.php" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found PHP source files"
    fi
    
    return $score
}

# .NET/C# Detection
detect_dotnet() {
    local score=0
    
    if [[ -n $(find . -name "*.csproj" -o -name "*.vbproj" -o -name "*.fsproj" -type f 2>/dev/null | head -1) ]]; then
        DETECTED_LANGUAGE=".NET/C#"
        BUILD_TOOL="dotnet"
        PACKAGE_MANAGER="nuget"
        TEST_FRAMEWORK="xunit/nunit"
        score=$((score + 100))
        print_color "$GREEN" "✓ Found .NET project file"
    fi
    
    if [[ -f "*.sln" ]]; then
        score=$((score + 10))
        print_color "$YELLOW" "  Found solution file"
    fi
    
    # Check for C# files
    if [[ -n $(find . -name "*.cs" -type f 2>/dev/null | head -1) ]]; then
        score=$((score + 20))
        print_color "$YELLOW" "  Found C# source files"
    fi
    
    return $score
}

# Main detection logic
main() {
    print_color "$BLUE" "🔍 Starting Language Detection..."
    echo "================================================"
    
    # Calculate file statistics
    calculate_file_stats
    echo "================================================"
    
    # Run all detection functions and collect scores
    declare -A scores
    
    detect_java || scores["Java"]=$?
    detect_python || scores["Python"]=$?
    detect_javascript || scores["JavaScript"]=$?
    detect_go || scores["Go"]=$?
    detect_ruby || scores["Ruby"]=$?
    detect_c || scores["C"]=$?
    detect_rust || scores["Rust"]=$?
    detect_php || scores["PHP"]=$?
    detect_dotnet || scores["DotNet"]=$?
    
    # Find the highest scoring language
    max_score=0
    for lang in "${!scores[@]}"; do
        if [[ ${scores[$lang]} -gt $max_score ]]; then
            max_score=${scores[$lang]}
            CONFIDENCE_SCORE=$max_score
        fi
    done
    
    echo "================================================"
    
    # Output results
    if [[ -n "$DETECTED_LANGUAGE" ]]; then
        print_color "$GREEN" "✅ Detection Complete!"
        echo ""
        print_color "$BLUE" "📋 Results:"
        echo "  Language: $DETECTED_LANGUAGE"
        echo "  Build Tool: $BUILD_TOOL"
        echo "  Package Manager: $PACKAGE_MANAGER"
        echo "  Test Framework: $TEST_FRAMEWORK"
        echo "  Confidence Score: $CONFIDENCE_SCORE%"
        
        # Export results as environment variables
        export DETECTED_LANGUAGE
        export BUILD_TOOL
        export PACKAGE_MANAGER
        export TEST_FRAMEWORK
        export CONFIDENCE_SCORE
        
        # Write results to file for Jenkins to read
        cat > language-detection-results.json <<EOF
{
    "language": "$DETECTED_LANGUAGE",
    "buildTool": "$BUILD_TOOL",
    "packageManager": "$PACKAGE_MANAGER",
    "testFramework": "$TEST_FRAMEWORK",
    "confidenceScore": $CONFIDENCE_SCORE
}
EOF
        
        print_color "$GREEN" "✅ Results saved to language-detection-results.json"
        
    else
        print_color "$RED" "❌ Could not detect programming language"
        print_color "$YELLOW" "Please ensure your project contains recognizable project files"
        exit 1
    fi
}

# Run main function
main "$@" 