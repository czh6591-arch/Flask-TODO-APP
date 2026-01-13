# -----------------------------------------------------------------------------
# 构建参数
# -----------------------------------------------------------------------------
ARG NODE_VERSION=20

# Git 仓库配置
ARG GIT_REPO=https://github.com/czh6591-arch/Flask-TODO-APP.git
# 锁定的 commit id（可通过 --build-arg GIT_COMMIT=xxx 覆盖）
ARG GIT_COMMIT=24d6ad18fb1e48719f103e0fdedfd08551a8eb0e

FROM node:${NODE_VERSION}-alpine AS code-fetcher

# 安装 git
RUN apk add --no-cache git

ARG GIT_REPO
ARG GIT_COMMIT

WORKDIR /app

# 克隆仓库并切换到指定版本
RUN echo "========================================" && \
    echo "Cloning repository: ${GIT_REPO}" && \
    echo "Checking out: ${GIT_COMMIT}" && \
    echo "========================================" && \
    git clone ${GIT_REPO} . && \
    git checkout ${GIT_COMMIT} && \
    rm -rf .git

WORKDIR /app

# 从 code-fetcher 阶段复制代码
COPY --from=code-fetcher /app .

# 安装依赖并构建
RUN npm ci && \
    npm install && \
    npm run build

