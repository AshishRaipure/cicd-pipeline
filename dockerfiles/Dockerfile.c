# Multi-stage Dockerfile for C/C++ Applications

# Stage 1: Build stage
FROM gcc:12-bullseye AS builder

# Install build tools and dependencies
RUN apt-get update && apt-get install -y \
    cmake \
    make \
    autoconf \
    automake \
    libtool \
    pkg-config \
    libssl-dev \
    libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copy source code
COPY . .

# Build based on build system
RUN if [ -f "CMakeLists.txt" ]; then \
        mkdir build && cd build && \
        cmake .. -DCMAKE_BUILD_TYPE=Release && \
        make -j$(nproc); \
    elif [ -f "Makefile" ] || [ -f "makefile" ]; then \
        make clean && make -j$(nproc); \
    elif [ -f "configure.ac" ] || [ -f "configure.in" ]; then \
        autoreconf -fiv && \
        ./configure && \
        make -j$(nproc); \
    else \
        gcc -O3 -Wall -o app *.c; \
    fi

# Stage 2: Runtime stage
FROM debian:bullseye-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libssl1.1 \
    libcurl4 \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

WORKDIR /app

# Copy the binary from builder
COPY --from=builder --chown=appuser:appgroup /build/build/app* /build/app* /build/src/app* ./

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["./app", "--health-check"]

USER appuser

EXPOSE 8080

ENTRYPOINT ["./app"] 