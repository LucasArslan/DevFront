# Récupération d'une image de base Node.js pour la phase de build
FROM node:lts-alpine AS build

# Répertoire de travail dans le container
WORKDIR /app

# Copie des fichiers de dépendances pour profiter du cache Docker
COPY package*.json ./

# Installation des dépendances
RUN npm install

# Copie du reste du code source
COPY . .

# URL de l'API en local (pour la prod, elle sera remplacée par /api dans Dockerfile.prod)
ENV VITE_API_URL=http://localhost:5000

# Construction du bundle de production dans /app/dist
RUN npm run build

# Image finale Nginx pour servir uniquement les fichiers statiques générés
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
