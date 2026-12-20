FROM nginxinc/nginx-unprivileged:stable-alpine
# Imagen base minimalista; se actualizan paquetes del SO para cerrar CVE con parche (RA-5)
USER root
RUN apk upgrade --no-cache
# Vuelve al usuario sin privilegios (nginx, uid 101): el contenedor NO corre como root
USER 101
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html app.js /usr/share/nginx/html/
EXPOSE 8080
