FROM node:14
WORKDIR /app
COPY . .
RUN npm install
ENV JWT_SECRET=changeme
EXPOSE 3000
CMD ["npm", "start"]
