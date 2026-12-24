FROM node:24-alpine
WORKDIR /app/backend
COPY backend/package.json backend/package-lock.json ./
RUN npm ci --omit=dev
COPY backend ./
COPY frontend /app/frontend
COPY models/v2.0/metadata.json /app/models/v2.0/metadata.json
USER node
CMD ["node", "server.js"]
