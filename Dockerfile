FROM nginx:alpine

COPY index.html /usr/share/nginx/html/index.html

# Cloud Run 默认监听 8080 端口
RUN sed -i 's/listen\s*80;/listen 8080;/g' /etc/nginx/conf.d/default.conf

EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
