# Session Kinds & States

The words that a Server uses for Sessions.

## canfar.models.types.Kind

```python
Kind: TypeAlias = Literal[
    "desktop",
    "notebook",
    "carta",
    "headless",
    "firefly",
    "desktop-app",
    "contributed",
]
```

What a Session runs.

- `headless`: a command, which ends by itself.
- `notebook`: JupyterLab.
- `desktop`: a Linux desktop.
- `carta`: the image viewer CARTA.
- `firefly`: the image and catalogue viewer Firefly.
- `contributed`: a web application that another user made.
- `desktop-app`: a program inside a desktop, which only the desktop can start.

All but `headless` are interactive. You use them in a browser.

## canfar.models.types.Pruneable

```python
Pruneable: TypeAlias = Literal[
    "desktop", "notebook", "carta", "headless", "firefly", "contributed"
]
```

Kinds of Session that `canfar create` and `canfar prune` accept.

## canfar.models.types.Status

```python
Status: TypeAlias = Literal[
    "Pending",
    "Running",
    "Terminating",
    "Succeeded",
    "Completed",
    "Error",
    "Failed",
]
```

State of a Session.

- `Pending`: it waits for free resources, or gets ready to run.
- `Running`: it runs.
- `Terminating`: the Server is stopping it.
- `Completed`: it ended without an error.
- `Failed`: it ended with an error or at its time limit, or it could not start.
- `Succeeded` and `Error`: names that current Servers no longer report.

A Session that is `Completed` or `Failed` stays that way until the Server deletes it.
