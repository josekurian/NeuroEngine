FROM node:20-alpine

WORKDIR /app

COPY frontend/neuro-web/package.json ./
RUN npm install

COPY frontend/neuro-web/ ./

EXPOSE 8051

CMD ["npm", "run", "dev"]
