# Multi-stage Dockerfile for Java Applications
# Supports both Maven and Gradle builds

# Stage 1: Build stage
FROM maven:3.9-eclipse-temurin-17-alpine AS maven-build
WORKDIR /app
COPY pom.xml ./
RUN mvn dependency:go-offline -B
COPY src ./src
RUN mvn clean package -DskipTests

# Alternative Gradle build stage
FROM gradle:8.4-jdk17-alpine AS gradle-build
WORKDIR /app
COPY build.gradle* gradle.properties* settings.gradle* ./
COPY gradle ./gradle
RUN gradle dependencies --no-daemon
COPY src ./src
RUN gradle build -x test --no-daemon

# Stage 2: Runtime stage
FROM eclipse-temurin:17-jre-alpine
RUN apk add --no-cache curl bash

# Create non-root user for security
RUN addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup

WORKDIR /app

# Copy JAR from appropriate build stage
# Use build arg to select build tool
ARG BUILD_TOOL=maven
COPY --from=maven-build --chown=appuser:appgroup /app/target/*.jar app.jar
# Uncomment for Gradle:
# COPY --from=gradle-build --chown=appuser:appgroup /app/build/libs/*.jar app.jar

# Add health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/actuator/health || exit 1

# Switch to non-root user
USER appuser

# JVM optimization flags
ENV JAVA_OPTS="-XX:MaxRAMPercentage=75.0 \
    -XX:+UseG1GC \
    -XX:+UseStringDeduplication \
    -Djava.security.egd=file:/dev/./urandom"

EXPOSE 8080

ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar app.jar"] 