FROM ollama/ollama:latest

# Set working directory
WORKDIR /root

# Expose Ollama port
EXPOSE 11434

# Pull default model on startup
CMD ["sh", "-c", "ollama serve & sleep 10 && ollama pull mistral && wait"]
