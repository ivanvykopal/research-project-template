FROM pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime

WORKDIR /workspace

COPY pyproject.toml ./
COPY src ./src
COPY configs ./configs

RUN pip install --no-cache-dir -e ".[wandb]"

# The smoke experiment proves the pipeline runs inside the container:
#   docker run --rm {{ cookiecutter.project_slug }} \
#     python -m {{ cookiecutter.package_name }}.train +experiment=smoke
COPY . .

CMD ["python", "-m", "{{ cookiecutter.package_name }}.train", "+experiment=smoke"]
