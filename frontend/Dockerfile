# ---- Stage 1: builder (Node + pnpm 构建 Vite 产物) ----
FROM docker.1ms.run/library/node:22-alpine AS builder

# 启用 corepack 并激活 pnpm
RUN corepack enable && corepack prepare pnpm@latest --activate

WORKDIR /app

# 先单独拷贝 lockfile，利用 docker 缓存层加速依赖安装
COPY package.json pnpm-lock.yaml ./

RUN pnpm install --frozen-lockfile

# 拷贝源码并构建（产物输出到 /app/dist）
COPY . .

RUN node_modules/.bin/tsc -b && node_modules/.bin/vite build

# ---- Stage 2: runner (nginx 静态托管) ----
FROM docker.1ms.run/library/nginx:alpine AS runner

# 拷贝构建产物到 nginx 默认静态目录
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
