---
icon: lucide/key-round
---

<div id="authentication-and-servers"></div>

# Log in and select a Server

Log in to an Identity Provider (IDP), select the Science Platform Server that runs your Sessions, and manage your saved
logins. A program can use a token instead of a saved login.

[Install the client](../client/get-started.md#install) first. You need an account at one of the two built-in IDPs.

| IDP | Account | Login | Servers |
| --- | --- | --- | --- |
| `cadc` | CADC account [with access to the platform](../platform/get-started.md#get-access) | X.509 certificate | `canfar`, built in |
| `srcnet` | Account of the SKA Regional Centre Network (SRCNet) | In the browser | Found by the login |

A saved login is an Authentication Record. One record and one Server are active, and the client saves both together.
Every command uses them. A Session stays on the Server where you launched it, so you do not see it while another
Server is active.

<span id="login"></span>

## Log in { #log-in }

Name the IDP, or leave it out and the client asks for one by number.

```bash title="On your computer"
canfar login
```

Login logs you in to the IDP, [looks for the Servers](#discovery-outcomes) that accept this login, and asks for one by
number if it finds several. Then it saves the record and the Servers, and makes the record and the selected Server
active. With `--dev`, it also looks for development Servers.

!!! warning "Login saves nothing until you select a Server"
    If you leave the choice of an IDP or a Server with Ctrl-C, the client forgets the login and the Servers that it
    found. The command still exits with 0.

<span id="discovery-outcomes"></span>

### Read the result of the Server check

While login looks for several Servers, it draws one square per Server on stderr, in the order of the Server Names. It
draws them again every second. With one Server, as for `cadc`, it prints only the line that starts with `Checked`. The
last lines stay on the screen:

```text
x + + + ~
+ 3 discovered   ~ 1 timeout   x 1 unreachable   ! 0 failed
Checked 5 servers in 10.1s with a 10s request timeout.
1 timed out. To wait longer, run canfar login srcnet --timeout 20
```

Without colour, or with `NO_COLOR` set, each coloured square is the sign from this table.

| Sign | Outcome | Meaning |
| --- | --- | --- |
| `+` | discovered | The Server answered and offers Sessions that the client can use. |
| `~` | timeout | The Server did not answer within `--timeout` seconds, 10 by default. Login then prints the same command with twice the `--timeout`, up to 300. |
| `x` | unreachable | The connection failed, for example on DNS or TLS. |
| `!` | failed | The Server answered with an error, or with capabilities that the client cannot use. |
| `.` | pending | The check is still running. After Ctrl-C, the last line says how many Servers login did not check. |

If login finds no Server, the squares still appear before the error. If no registry of Servers answers,
[the error](cli-help.md#error-codes) comes without squares. A Server from an earlier login that fails this time keeps
its saved details, and `canfar server ls` still lists it. Login offers it only if its address still answers.

Put [`-v`](logging.md) before `login` to see the Server Name next to each square and how long each registry took. Use
`-vv` to see the reason behind each outcome.

```bash title="On your computer"
canfar -v login srcnet
```

<span id="cadc-x509"></span>

## Log in to CADC { #cadc }

```bash title="On your computer"
canfar login cadc
```

The client asks for your CADC username and password only when your certificate is missing or expired. It saves the new
certificate as `~/.ssl/cadcproxy.pem` and asks CADC for 30 days. This request ignores `--timeout` and waits 30
seconds. Use `--force` only to replace a certificate that is still valid. The
[VOSpace command-line tools](../platform/storage/vospace.md#vostools) read the same file.

**When the certificate has expired**, a command that contacts the Server fails, and most commands print
[the message that names the repair](../client/bug-reports.md#certificate-expired). Run `canfar login cadc`. No other
command can renew the certificate.

**In a Session on the CADC Server**, the Server writes a new certificate over `~/.ssl/cadcproxy.pem` at each launch
and each renewal of a Session. That certificate lasts 7 days. A login of your own in a Session therefore lasts only
until your next launch, so count on 7 days there. A new installation of the client reads this file, so the client works
in a Session without a login. An interactive Session ends before the certificate, by default after 4 days. A `headless`
Session can run for 14 days. If its script still uses the client after 7 days, launch or renew a Session before that,
which writes a new certificate.

The file `~/.canfar/config.yaml` is in your home directory too, so a saved login is there in the next Session. It keeps
the expiry of your last login. If the client reports an expired certificate in a new Session, run `canfar login cadc`.
The client reads the new file and asks for no password.

<span id="srcnet-oidc-device-authorization"></span>

## Log in to SRCNet { #srcnet }

SRCNet uses a login in the browser. You never type a password into the client.

```bash title="On your computer"
canfar login srcnet
```

1. The client prints a link, a code and a QR code. It also opens the link in your default browser when it can.
2. If no browser opens, open the link on any computer or phone. This also works when the client runs on a remote
   machine.
3. Log in on that web page and approve the request.
4. Wait until the client reports the approval, then type the number of a Server.

Without the QR code, the output looks like this:

```text
Starting OIDC Device Authentication
✓ OIDC Configuration discovered successfully
✓ OIDC device registered successfully
✓ Follow the link below to authorize:
  https://ska-iam.stfc.ac.uk/approve?code=ABC123
Code: ABC123
Waiting for approval
✓ OIDC device authenticated successfully
✓ Successfully authenticated as USERNAME
Select a Science Platform Server
  1. canSRC (ivo://canfar.net/src/skaha)
  2. espSRC (ivo://espsrc.iaa.csic.es/skaha)
  3. sweSRC (ivo://swesrc.chalmers.se/skaha)
Number [1/2/3]: 1
✓ Login completed successfully
```

Each `canfar login srcnet` registers the client again and starts a new request, even when you have a saved login and
give no `--force`. The IDP decides how long the code is valid, and `--timeout` does not change that. If you refuse the
request, the code expires, or the network fails, login stops with an error. Run the command again.

After the login, other commands renew the access token without a browser. If the client cannot renew it, the command
fails. Run `canfar login srcnet`. If the IDP times out or fails for a moment, the client keeps your saved login. Run
the command again.

The secret of the registered client has its own expiry, which the client saves when the IDP reports it. After that
expiry, the client cannot renew the access token, and uses it while it is still valid. A record without the expiry
still tries to renew.

<span id="server-selection"></span>
<span id="manage-servers"></span>

## Select a Server { #select-a-server }

List the saved Servers of the active login with their [limits](../platform/sessions/limits.md#server-limits). If there
is none, the client looks for Servers and saves the result. On a new installation, all limits are `unknown` until your
first login.

```bash title="On your computer"
canfar server ls
```

Select a Server by its Server Name, or by its URI of the International Virtual Observatory Alliance (IVOA), such as
`ivo://cadc.nrc.ca/skaha`.

```bash title="On your computer"
canfar server use SERVER_NAME
```

```text
✓ Active server set to sweSRC
```

The client asks the Server for its version and limits before it saves the selection. It waits 2 seconds, and this
command has no `--timeout`. The client always saves the Server Name, even when you select by URI.

<span id="switch-idp"></span>

### Change between the CANFAR Server and an SRCNet Server

The CANFAR Server takes the `cadc` login, and the SRCNet Servers take the `srcnet` login.

```bash title="On your computer"
canfar login srcnet
canfar auth use cadc
canfar auth use srcnet
canfar server use espSRC
```

1. You need `canfar login srcnet` once.
2. `canfar auth use cadc` goes back to the CANFAR Server.
3. `canfar auth use srcnet` returns to the SRCNet Server that you used last.
4. `canfar server use espSRC` selects another Server of the same login.

If the login has several Servers and no last one, `canfar auth use` asks for a number. Like `canfar server use`, it
waits 2 seconds for the version and limits of the Server.

The storage of the CADC, `arc` and `vault`, always uses your `cadc` login, even while an SRCNet Server is active.
`canfar login cadc` makes `cadc` the active login. Run `canfar auth use srcnet` afterwards to go back.

<span id="inspect-authentication"></span>
<span id="change-or-remove-state"></span>

## Show, change and remove saved logins { #records }

| Task | Command |
| --- | --- |
| Show the active login and its Server | `canfar auth show`, or `canfar auth` |
| Print only the name of the active Server, in quotes | `canfar config get active.server -o json` |
| List all saved logins | `canfar auth ls` |
| Make another saved login active | `canfar auth use IDP` |
| Remove one login and its Servers | `canfar auth rm IDP` |
| Remove all logins and Servers | `canfar auth purge --force` |

!!! note "A new installation already shows `cadc` and `canfar`"
    `canfar auth show` does not prove that you logged in. Its `Expiry` is `N/A` until `canfar login cadc` or
    `canfar server use` has saved the end of a certificate.

<span id="machine-output-rules"></span>
For a program, add `-o json` or `-o yaml` to `canfar auth show` or `canfar auth ls`. This
[machine output](cli-help.md#machine-output) holds the IDP, its name, the mode, the expiry, the active state and the
Server Name. It holds no credential.

<span id="remove-saved-auth-state"></span>

### Remove a saved login

`canfar auth rm IDP` asks first only when that login is the active one, and `--force` skips the question. What happens
next depends on your other logins:

- **It was the active login, and you have others.** Another login becomes active, with no Server. Run
  `canfar server ls`, then `canfar server use SERVER_NAME`.
- **It was the only login.** The client resets all logins and Servers to those of a new installation, as
  `canfar auth purge --force` does.

`canfar auth purge` refuses to run without `--force`. It keeps your registry credentials and your console settings.
Neither command deletes the certificate file `~/.ssl/cadcproxy.pem`.

There is no logout command. `canfar registry logout` removes only the credential of a Container Registry.

<span id="python-equivalents"></span>

## Log in from Python { #python }

`canfar.login()` saves the login and the Servers that it finds. It does not make them active.
[`authentication.use(IDP)`](../client/authentication.md) then makes a saved login active, with the Server that you
last used with it or with none. [`server.use()`](../client/server.md) takes a Server Name or an IVOA URI. Select the
Server before you make a client such as `Session()`.

```python title="On your computer"
import canfar
from canfar import authentication, server

canfar.login("srcnet")
authentication.use("srcnet")
for found in server.list_servers():
    print(found.name)
server.use("canSRC")
```

```text
Verification URL: https://ska-iam.stfc.ac.uk/approve
Verification URL (complete): https://ska-iam.stfc.ac.uk/approve?code=ABC123
Device code: ABC123
Waiting for approval.
Discovering servers for 'srcnet'.
Authenticated for 'srcnet'.
canSRC
espSRC
sweSRC
```

Python opens no browser and prints no QR code. Open the link yourself. It never prints the secret device token.

`canfar.login(IDP)` returns `True` when that IDP has a saved login. If one exists already, it prints
`Already authenticated for 'srcnet'.` and returns `True` without a check. Pass `force=True` to log in again.

!!! warning "Python cannot get a CADC certificate"
    A new installation already has a record for `cadc`, so `canfar.login("cadc")` returns `True` without a check.
    `canfar.login("cadc", force=True)` only reads `~/.ssl/cadcproxy.pem`, and raises
    `canfar.authentication.AuthenticationError` when the file holds no valid certificate. Run `canfar login cadc` in a
    terminal first.

A failed login raises `canfar.authentication.AuthenticationError` and saves nothing. `canfar.login()` raises
`KeyError` for an IDP that it does not know, and `canfar.server.ServerDiscoveryError` when it finds no Server.

In a notebook, or in any program with a running event loop, use the async login. Run `server.use()` and
`server.list_servers()` in a thread, because they can start an event loop of their own.

```python
import asyncio

import canfar
from canfar import authentication, server

await canfar.alogin("srcnet")
authentication.use("srcnet")
await asyncio.to_thread(server.use, "canSRC")
```

## Give a program a token { #token }

A program that already has a bearer token needs no saved login. Pass the token and the address of the Server. The
address is the URL that `canfar server ls` prints, then `/` and the version.

```python title="On your computer"
import os

from canfar.sessions import Session

with Session(
    token=os.environ["MY_TOKEN"],
    url="https://ws-uv.canfar.net/skaha/v1",
) as session:
    print(session.fetch())
```

Without code changes, set two environment variables instead. The `canfar` commands read them too.

```bash title="On your computer"
export CANFAR_TOKEN="TOKEN"
export CANFAR_URL="https://ws-uv.canfar.net/skaha/v1"
canfar ps
```

Replace `TOKEN` with your token. These rules apply:

- A token without a URL raises an error. The client does not guess the Server.
- With a token, the client ignores the saved login. It does not check the expiry of the token and does not renew it.
- A certificate file works the same way, with `certificate=` or `CANFAR_CERTIFICATE`. If you set both, the client uses
  the token, by the [order of credentials](../client/client.md#credentials).
- Unset both variables before you log in to another IDP. The login commands
  [send them to every Server that they ask](../client/configuration.md#variables).

## Next steps

- [First Session with the CLI](quick-start.md) launches a notebook with your new login.
- [CLI commands](cli-help.md#canfar-login) lists every option of `canfar login`, `canfar auth` and `canfar server`.
- <span id="configuration-shape"></span><span id="configuration"></span><span id="the-configuration-file"></span>[Settings and variables](../client/configuration.md#file)
  shows `~/.canfar/config.yaml`, where the client saves your logins, the Servers and the selection.
