# Start from an official lightweight Python image.
# slim = smaller image size than the full python:3.11 image, but still has
# what we need (unlike alpine, which sometimes breaks with C-extension packages)
FROM python:3.11-slim

# Set the working directory inside the container.
# All following commands (COPY, RUN, CMD) run relative to this path.
WORKDIR /app

# Prevents Python from writing .pyc files and buffering stdout —
# both make container logs behave more predictably.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy only requirements.txt first, not the whole project.
# This lets Docker cache the pip install layer — as long as requirements.txt
# doesn't change, rebuilding the image won't re-run pip install every time.
COPY requirements.txt .

# Install dependencies. --no-cache-dir keeps the image smaller by not
# storing pip's download cache inside the container.
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of the application code.
# Done after pip install specifically so code changes don't invalidate
# the dependency-install cache layer.
COPY . .

# Document that the container listens on port 8000.
# This is informational only — it doesn't actually publish the port,
# that happens in docker-compose.yml or via `docker run -p`.
EXPOSE 8000

# The command that runs when the container starts.
# --host 0.0.0.0 is required so the server accepts connections from
# outside the container, not just localhost inside it.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
