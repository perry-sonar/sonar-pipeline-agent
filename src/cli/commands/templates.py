"""Templates CLI command."""

import click
from datetime import datetime

from ...learning import TemplateStorage
from ...models.learning import WorkflowTemplate


@click.group()
def templates() -> None:
    """Manage workflow templates."""
    pass


@templates.command("list")
@click.option("--scanner-type", help="Filter by scanner type")
def list_templates(scanner_type: str | None) -> None:
    """List stored templates."""
    storage = TemplateStorage()
    all_templates = storage.list_templates()

    if scanner_type:
        all_templates = [
            t for t in all_templates if t.scanner_type == scanner_type
        ]

    if not all_templates:
        click.echo("No templates found.")
        return

    click.echo(f"\nFound {len(all_templates)} template(s):\n")
    for template in all_templates:
        success_rate = (
            template.success_count / (template.success_count + template.failure_count)
            if (template.success_count + template.failure_count) > 0
            else 0.0
        )
        click.echo(f"ID: {template.id}")
        click.echo(f"  Repository Type: {template.repository_type}")
        click.echo(f"  Scanner Type: {template.scanner_type}")
        click.echo(f"  Languages: {', '.join(template.languages)}")
        click.echo(f"  Build Systems: {', '.join(template.build_systems)}")
        click.echo(f"  Success Rate: {success_rate:.1%}")
        click.echo(f"  Uses: {template.success_count + template.failure_count}")
        click.echo(f"  Created: {template.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        if template.last_used:
            click.echo(f"  Last Used: {template.last_used.strftime('%Y-%m-%d %H:%M:%S')}")
        click.echo()


@templates.command("show")
@click.argument("template_id")
def show_template(template_id: str) -> None:
    """Show template details."""
    storage = TemplateStorage()
    template = storage.get_template(template_id)

    if not template:
        click.echo(f"Template {template_id} not found.")
        return

    click.echo(f"\nTemplate: {template.id}\n")
    click.echo(f"Repository Type: {template.repository_type}")
    click.echo(f"Scanner Type: {template.scanner_type}")
    click.echo(f"Languages: {', '.join(template.languages)}")
    click.echo(f"Build Systems: {', '.join(template.build_systems)}")
    click.echo(f"Project Structure: {template.project_structure}")
    click.echo(f"Success Count: {template.success_count}")
    click.echo(f"Failure Count: {template.failure_count}")
    click.echo(f"Created: {template.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    if template.last_used:
        click.echo(f"Last Used: {template.last_used.strftime('%Y-%m-%d %H:%M:%S')}")
    click.echo("\nWorkflow Content:")
    click.echo("=" * 80)
    click.echo(template.workflow_content)
    click.echo("=" * 80)


@templates.command("delete")
@click.argument("template_id")
@click.confirmation_option(prompt="Are you sure you want to delete this template?")
def delete_template(template_id: str) -> None:
    """Delete a template."""
    from ...learning.storage_paths import get_template_file

    storage = TemplateStorage()
    template = storage.get_template(template_id)

    if not template:
        click.echo(f"Template {template_id} not found.")
        return

    file_path = get_template_file(template_id)
    if file_path.exists():
        file_path.unlink()
        click.echo(f"Template {template_id} deleted.")
    else:
        click.echo(f"Template file not found: {file_path}")

