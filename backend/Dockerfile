# backend/Dockerfile
# Hardened: pinned patch version, Alpine variant, non-root USER with COPY --chown
FROM dunglas/frankenphp:1.14.2-php8.4-alpine AS base

# Install PHP extensions required by Laravel
RUN install-php-extensions \
    pdo_mysql \
    mbstring \
    bcmath \
    opcache \
    pcntl \
    zip

# Patch base OS packages and ensure curl is available for Docker healthcheck
RUN apk upgrade --no-cache && apk add --no-cache curl

# Install Composer (pinned patch version)
COPY --from=composer:2.8.12 /usr/bin/composer /usr/bin/composer

# Create dedicated non-root user and group
RUN addgroup -g 10001 -S appuser && \
    adduser -u 10001 -S -G appuser -h /app appuser

WORKDIR /app

# Copy composer files first for Docker layer caching
COPY --chown=appuser:appuser composer.json composer.lock ./
RUN composer install --no-dev --no-scripts --no-autoloader --prefer-dist

# Copy application code with non-root ownership
COPY --chown=appuser:appuser . .

# Generate optimized autoload and finish composer install
RUN composer dump-autoload --optimize && \
    (composer run-script post-autoload-dump || true)

# Create symlink to frankenphp binary for Octane and prepare writable runtime directories
RUN ln -sf /usr/local/bin/frankenphp /app/frankenphp && \
    mkdir -p /app/storage/framework/cache /app/storage/framework/sessions /app/storage/framework/views /app/storage/logs /app/bootstrap/cache /app/database /data/caddy /config/caddy && \
    touch /app/database/database.sqlite && \
    chown -R appuser:appuser /app /data/caddy /config/caddy && \
    chmod -R 775 /app/storage /app/bootstrap/cache /app/database /data/caddy /config/caddy

# No secrets in Dockerfile: APP_KEY, DB_PASSWORD etc. are injected via environment variables at runtime
ENV XDG_CONFIG_HOME=/config \
    XDG_DATA_HOME=/data

# Run container as non-root user
USER appuser

EXPOSE 8000

# Run with FrankenPHP on unprivileged port 8000
CMD ["php", "artisan", "octane:frankenphp", "--host=0.0.0.0", "--port=8000"]
