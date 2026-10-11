FROM nginx:latest
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /usr/share/nginx/html/
COPY .env /usr/share/nginx/html/.env
EXPOSE 80
