try:
    from openenv.core.env_server.http_server import create_app
except Exception as e:
    raise ImportError(
        "openenv is required for the web interface. Install dependencies with '\n     uv sync\n'"
    ) from e

# FIXED: Standardized import logic to match your 'Action' and 'Observation' names
try:
    from models import Action, Observation
    from server.bizops_env_environment import BizopsEnvironment
except (ImportError, ModuleNotFoundError):
    from ..models import Action, Observation
    from .bizops_env_environment import BizopsEnvironment

# FIXED: Passed the correct classes to create_app
app = create_app(
    BizopsEnvironment,
    Action,         # Changed from BizopsAction
    Observation,    # Changed from BizopsObservation
    env_name="bizops_env",
    max_concurrent_envs=1,
)

def main(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    main(port=args.port)
