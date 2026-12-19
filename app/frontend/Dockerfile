FROM nginxinc/nginx-unprivileged:1.27-alpine
# Imagen base minimalista, ejecuta como usuario nginx (uid 101), no-root
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html app.js /usr/share/nginx/html/
EXPOSE 8080
