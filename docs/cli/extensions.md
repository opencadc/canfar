---
icon: lucide/puzzle
---

# CLI Extensions

A Python package can add a command of its own to `canfar`.

!!! note "You need v1.6.0 or later"

    Clients up to v1.5.2 do not look for extensions. `canfar version` prints the version that you have.

## Install and use an extension

Install the extension into the Python environment that holds the client. A package in another virtual environment,
or in a separate uv tool, adds no command.

| You installed the client with | Add the extension with |
| --- | --- |
| `uv tool install canfar` | `uv tool install canfar --with PACKAGE` |
| `pipx install canfar` | `pipx inject canfar PACKAGE` |
| `pip` in a virtual environment | `pip install PACKAGE` in the same environment |

`canfar --help` then lists the new command under Extensions, next to the summary of the package, or next to
`Installed extension.` when the package has none.

For example, [canfar-lab](https://github.com/astroai/canfar-lab) contributes the `lab` command. From a development
checkout of the client, preview it without changing the dependencies of the project:

```bash title="In the checkout"
uv run --with canfar-lab python -m canfar.cli.main --help
uv run --with canfar-lab python -m canfar.cli.main lab --help
```

An extension differs from a built-in command in two ways:

- **Options and output are its own.** The `-o` option of the built-in commands does not apply. Root options, such
  as `-v`, still stand before the command.
- **The client loads it only when you use it.** `canfar --help` and the completion of command names read the
  metadata of the package and import none of its code. Running the extension, or completing its arguments, loads
  its code and its dependencies. A missing dependency therefore breaks only that extension.

<span id="publish-an-extension"></span>

## Write an extension

An extension is a [Typer](https://typer.tiangolo.com/) application that your package registers in the entry-point
group `canfar.commands`.

1. Write the application. Each of its commands becomes a subcommand.

    ```python title="canfar_hello/__init__.py"
    import typer

    app = typer.Typer()


    @app.command()
    def world(name: str = "world") -> None:
        """Print a greeting."""
        typer.echo(f"Hello, {name}!")
    ```

2. Register the application in the `pyproject.toml` of your package. The name of the entry point, here `hello`,
   becomes the command. The `description` is its text in `canfar --help` and in its own help.

    ```toml title="pyproject.toml"
    [project]
    name = "canfar-hello"
    version = "0.1.0"
    description = "Say hello from canfar."
    dependencies = ["canfar", "typer"]

    [project.entry-points."canfar.commands"]
    hello = "canfar_hello:app"
    ```

3. Install the package into [the environment of the client](#install-and-use-an-extension).

`canfar --help` now lists `hello`, and the words `hello world --name Ada` after `canfar` print `Hello, Ada!`.

These rules apply to the entry point:

- **Target.** It must be a Typer application, not a function that calls one. A path with dots, such as
  `my_package.cli:commands.app`, works.
- **Dependencies.** The client installs nothing for an extension, not even the extras that an entry point names.
  List what your command needs in the `dependencies` of the package.
- **Name.** The client ignores an extension that has the name of a built-in command. When two extensions have the
  same name, it uses the one that it finds first.
