FROM nginx:alpine

# Copiar arquivos do frontend
COPY . /usr/share/nginx/html

# Configuração personalizada do nginx
COPY nginx.conf /etc/nginx/nginx.conf

# Expor porta 80
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
