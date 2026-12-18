# frontend/Dockerfile
# Multi-stage build, hardened: pinned patch versions, Alpine variant, non-root USER nginx

# Stage 1: Build the Vue.js application with Node.js (pinned version + Alpine)
FROM node:22.14.0-alpine3.21 AS build

WORKDIR /app

# Copy package files first for layer caching
COPY package.json package-lock.json ./
RUN npm ci

# Copy application source and build
COPY . .

# Build argument for API URL (injected at build time)
ARG VITE_API_BASE_URL=/api
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}

RUN npm run build

# Stage 2: Serve with Nginx (pinned version + Alpine + non-root USER)
FROM nginx:1.30.9-alpine3.24

# Patch base OS packages and configure nginx master config for non-root execution (pid in /tmp, remove root-only user directive)
RUN apk upgrade --no-cache && \
    sed -i 's/^user  nginx;/# user nginx;/' /etc/nginx/nginx.conf && \
    sed -i -E 's|(/var)?/run/nginx\.pid|/tmp/nginx.pid|g' /etc/nginx/nginx.conf && \
    mkdir -p /var/cache/nginx /var/log/nginx /etc/nginx/conf.d /usr/share/nginx/html && \
    chown -R nginx:nginx /var/cache/nginx /var/log/nginx /etc/nginx/conf.d /usr/share/nginx/html

# Copy custom nginx config and built static files with non-root ownership
COPY --chown=nginx:nginx nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=nginx:nginx --from=build /app/dist /usr/share/nginx/html

# Run container as non-root user
USER nginx

EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]
