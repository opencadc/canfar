---
icon: lucide/puzzle
---

# Contributed Applications

A Contributed Session runs a web application that the community provides, such as the code editor VS Code, the
reactive notebook marimo, or a terminal in the browser. Launch one of them, or offer an application of your own.

<span id="getting-started"></span>
<span id="launch-from-the-command-line-optional"></span>

## Launch an application

In the [Science Portal](https://www.canfar.net/science-portal/), [launch a Session](manage.md#launch) with the
**Kind** `contributed` and the **Image** of the application that you want. The form starts with `vscode`, which runs
VS Code in the browser. When the card of the Session shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind contributed
canfar create contributed IMAGE
canfar open SESSION_ID
```

The applications on offer differ from Server to Server.

<span id="troubleshooting"></span>

If the Session is `Running` but the page of the application does not open, see
[A Session does not open](../support/index.md#does-not-open). Report the Session ID and the image.

<span id="data-and-persistence"></span>

## Keep your files under `/arc`

The application starts with your home directory, `/arc/home/USERNAME`, as its `HOME`. It also sees
`/arc/projects/PROJECT/` and `/scratch`.

Save notebooks, code, and results under `/arc`, or in a VOSpace Service. Use `/scratch` only for temporary files,
because the Server deletes it when the Session ends.

An application can have a file dialog and path rules of its own. Check its documentation before you rely on a path.

<span id="contributing-your-app"></span>
<span id="contribute-an-application"></span>

## Offer an application of your own

By default, the rules for a contributed image are the same on every Server.

1. **Build the image.** [What the Server requires](../containers/build.md#requirements) has the rules for every
   image, such as a user that is never root. A contributed application also follows these rules:

    - It answers HTTP on TCP port 5000, on all network interfaces and not only on `localhost`.
    - The `ENTRYPOINT` or `CMD` of the image starts it, without a question to the user. The Server passes no
      command.
    - It uses relative links, or a base address that you can set. The browser opens
      `https://HOST/session/contrib/SESSION_ID/`, and the Server removes this prefix before the request reaches the
      application. The variable `skaha_sessionid` holds the Session ID.

2. **Test it on your computer.** Run the image as a user without privileges, then open `http://localhost:5000`.

    ```bash title="On your computer"
    docker run --rm --user 12345:12345 --cap-drop ALL -p 5000:5000 IMAGE
    ```

    This test does not cover the prefix in the address. On the platform, `HOME` is also another directory.

3. **Push the image and label it.** [Push it](../containers/registry.md#push) to a registry that the Server trusts,
   and give it the [label](../containers/registry.md#label) `contributed`, so that the Server lists it.
4. **Launch it.** Run `canfar create contributed images.canfar.net/PROJECT/IMAGE:TAG` and open the Session.

By default, the application has about 5 minutes to answer on port 5000. Until then the Session is `Pending`. After
that, the Server stops the container and starts it again. To see what the application printed, run
`canfar logs SESSION_ID`.

<span id="whats-next"></span>
<span id="related-guides"></span>

To offer the application to every user of CANFAR, write to [support@canfar.net](mailto:support@canfar.net).
