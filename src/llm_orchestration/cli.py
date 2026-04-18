"""
CLI interface for LLM Orchestration Layer
"""
import click
import asyncio
import json
from typing import Optional
import structlog

from llm_orchestration.config.settings import OrchestratorConfig, load_config
from llm_orchestration.core.orchestrator import Orchestrator
from llm_orchestration.utils.logging import setup_logging


# Setup logging
setup_logging()
logger = structlog.get_logger(__name__)


@click.group()
def cli():
    """LLM Orchestration Layer CLI"""
    pass


@cli.command()
@click.option("--prompt", "-p", required=True, help="Input prompt")
@click.option("--models", "-m", multiple=True, help="Models to use")
@click.option("--config", "-c", default=None, help="Config file path")
@click.option("--strategy", "-s", default="basic", help="Prompt strategy")
def generate(prompt: str, models: tuple, config: Optional[str], strategy: str):
    """Generate response using orchestrated LLMs"""
    try:
        cfg = load_config(config)
        orchestrator = Orchestrator(cfg)
        
        async def run():
            response = await orchestrator.generate(
                prompt=prompt,
                models=list(models) if models else None,
                prompt_strategy=strategy,
            )
            return response
        
        result = asyncio.run(run())
        
        click.echo(click.style("✓ Generation Complete", fg="green"))
        click.echo(f"\nContent:\n{result.content}\n")
        click.echo(f"Request ID: {result.request_id}")
        click.echo(f"Model Used: {result.model_used}")
        click.echo(f"Confidence: {result.confidence:.2%}")
        click.echo(f"Execution Time: {result.metadata.execution_time:.2f}s")
        click.echo(f"Total Cost: ${result.metadata.total_cost:.4f}")
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


@cli.command()
@click.option("--config", "-c", default=None, help="Config file path")
def models(config: Optional[str]):
    """List available models"""
    try:
        cfg = load_config(config)
        orchestrator = Orchestrator(cfg)
        
        available = orchestrator.model_manager.get_available_models()
        stats = orchestrator.model_manager.get_model_stats()
        
        click.echo(click.style("Available Models:", fg="cyan", bold=True))
        for model in available:
            model_config = orchestrator.model_manager.get_model_config(model)
            click.echo(f"\n  {model}")
            click.echo(f"    Provider: {model_config.provider}")
            click.echo(f"    Capabilities: {', '.join(model_config.capabilities)}")
            click.echo(f"    Cost: ${model_config.cost_per_1k_input}/1k input tokens")
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


@cli.command()
@click.option("--config", "-c", default=None, help="Config file path")
def stats(config: Optional[str]):
    """Show orchestrator statistics"""
    try:
        cfg = load_config(config)
        orchestrator = Orchestrator(cfg)
        
        stats_data = orchestrator.get_stats()
        budget = orchestrator.cost_optimizer.get_budget_status()
        
        click.echo(click.style("Orchestrator Statistics:", fg="cyan", bold=True))
        click.echo(f"\nModels:")
        click.echo(f"  Total: {stats_data['models']['total_models']}")
        click.echo(f"  Available: {stats_data['models']['available_models']}")
        
        click.echo(f"\nBudget:")
        click.echo(f"  Limit: ${budget['budget_limit']:.2f}")
        click.echo(f"  Current: ${budget['current_cost']:.2f}")
        click.echo(f"  Remaining: ${budget['remaining']:.2f}")
        click.echo(f"  Usage: {budget['usage_percentage']:.1f}%")
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


@cli.command()
@click.option("--config", "-c", default=None, help="Config file path")
def health(config: Optional[str]):
    """Check orchestrator health"""
    try:
        cfg = load_config(config)
        orchestrator = Orchestrator(cfg)
        
        async def run():
            return await orchestrator.health_check()
        
        health_data = asyncio.run(run())
        
        if health_data.get("orchestrator"):
            click.echo(click.style("✓ Orchestrator is healthy", fg="green"))
        else:
            click.echo(click.style("✗ Orchestrator is unhealthy", fg="red"))
        
        click.echo(f"\nHealth Status:")
        click.echo(json.dumps(health_data, indent=2))
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


@cli.command()
@click.option("--config", "-c", default=None, help="Config file path")
@click.option("--output", "-o", required=True, help="Output file path")
def export_metrics(config: Optional[str], output: str):
    """Export cost metrics"""
    try:
        cfg = load_config(config)
        orchestrator = Orchestrator(cfg)
        
        orchestrator.cost_optimizer.export_metrics(output)
        click.echo(click.style(f"✓ Metrics exported to {output}", fg="green"))
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


@cli.command()
@click.option("--host", "-h", default="0.0.0.0", help="Server host")
@click.option("--port", "-p", default=8000, type=int, help="Server port")
@click.option("--config", "-c", default=None, help="Config file path")
def server(host: str, port: int, config: Optional[str]):
    """Start API server"""
    try:
        from llm_orchestration.api.server import run_api
        
        cfg = load_config(config) if config else None
        click.echo(click.style(f"Starting API server on {host}:{port}...", fg="cyan"))
        run_api(cfg, host=host, port=port)
    
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"))
        raise click.Abort()


if __name__ == "__main__":
    cli()
