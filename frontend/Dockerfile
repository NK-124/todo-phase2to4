# Stage 1: Build the Next.js application
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package.json and package-lock.json to leverage Docker cache
COPY package.json ./
COPY package-lock.json ./

# Install dependencies
RUN npm install
# Install type definitions for js-cookie
RUN npm install --save-dev @types/js-cookie

# Copy the rest of the application code
COPY . .

# Build the Next.js application
RUN npm run build

# Stage 2: Run the Next.js application
FROM node:20-alpine AS runner

WORKDIR /app

# Set environment variables for Next.js to run in production mode
ENV NODE_ENV=production

# Copy necessary files from the builder stage
# These include the .next folder, public assets, and package.json (for npm start)
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./package.json

# Expose the port Next.js listens on
EXPOSE 5000

# Command to run the Next.js application
CMD ["npm", "start"]
