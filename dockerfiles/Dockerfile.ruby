# Multi-stage Dockerfile for Ruby Applications

# Stage 1: Build stage
FROM ruby:3.2-alpine AS builder

# Install build dependencies
RUN apk add --no-cache \
    build-base \
    postgresql-dev \
    nodejs \
    yarn \
    git \
    tzdata

WORKDIR /app

# Copy Gemfile
COPY Gemfile* ./

# Install gems
RUN bundle config set --local deployment 'true' && \
    bundle config set --local without 'development test' && \
    bundle install --jobs 4 --retry 3

# Copy application code
COPY . .

# Precompile assets for Rails apps
RUN if [ -f "config/application.rb" ]; then \
        bundle exec rails assets:precompile; \
    fi

# Stage 2: Runtime stage
FROM ruby:3.2-alpine

# Install runtime dependencies
RUN apk add --no-cache \
    postgresql-client \
    nodejs \
    tzdata \
    curl \
    bash

# Create non-root user
RUN addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup

WORKDIR /app

# Copy gems from builder
COPY --from=builder --chown=appuser:appgroup /usr/local/bundle /usr/local/bundle
COPY --from=builder --chown=appuser:appgroup /app /app

# Set Rails environment
ENV RAILS_ENV=production \
    RACK_ENV=production \
    RAILS_LOG_TO_STDOUT=true \
    RAILS_SERVE_STATIC_FILES=true \
    PORT=3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:3000/health || exit 1

USER appuser

EXPOSE 3000

# Start application
CMD if [ -f "config.ru" ]; then \
        bundle exec puma -C config/puma.rb; \
    else \
        bundle exec ruby app.rb; \
    fi 