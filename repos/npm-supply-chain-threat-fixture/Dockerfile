FROM node:20
WORKDIR /app
COPY package.json .npmrc ./
RUN npm install --force --legacy-peer-deps
COPY . .
CMD ["npm", "start"]
