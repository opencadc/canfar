# Download CADC Archive Data

Download observations from the archives of the Canadian Astronomy Data Centre (CADC) into your project directory with `cadcget`, and find them with `cadc-tap`. The archives hold data of telescopes such as CFHT, JCMT, and Gemini.

An archive file has an identifier, such as `cadc:CFHT/806045o.fits.fz`. It is not a path in ARC or Vault, so `canfar data` and your Storage Identifiers do not reach it.

The work has three steps:

1. Find the observations in the [CADC search pages](<https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/>) or with a [TAP query](<#query>), and note their identifiers.
2. [Download the files](<#download>) in a Session into `/arc/projects/PROJECT/`. There they stay after the Session, and your project can read them. Keep large downloads out of your home directory.
3. Copy what one run needs to `/scratch`, process it there, and [save the results under `/arc`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#scratch>).

## Install the tools

In your Session

```bash
pip install cadcdata cadctap
```

`cadcdata` has the commands `cadcget` and `cadcinfo`, and `cadctap` has `cadc-tap`. Both install `cadcutils`, which has `cadc-get-cert`. To keep the tools for later Sessions, see [Install Python packages](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md#packages>).

## Download a file

Create the directory first, because `cadcget` does not create it. Then download one identifier with each call. Replace `PROJECT` with the name of your project.

In your Session

```bash
mkdir -p /arc/projects/PROJECT/raw
cadcget -o /arc/projects/PROJECT/raw/ CFHT/806045o.fits.fz
```

`cadcget` works by these rules:

- `-o` names the destination, a file or an existing directory.
- The `cadc:` in front of an identifier is optional.
- `cadcget` compares the size and the MD5 checksum of the download with the archive, and fails if they differ.
- A second run skips a file that is complete and equal. It can continue a download that stopped.

These commands get less than the whole file:

In your Session

```bash
cadcinfo CFHT/806045o.fits.fz
cadcget --fhead CFHT/806045o.fits.fz
cadcget -o /scratch/cutout.fits "CFHT/806045o.fits.fz?cutout=[1][10:120,20:30]"
```

The three commands do this:

- `cadcinfo` prints the size, the type, and the MD5 checksum without a download. It accepts several identifiers.
- `--fhead` downloads only the FITS headers.
- `?cutout=` after the identifier downloads a part of the image. Put the argument in quotes, so that the shell leaves the brackets alone. You cannot combine a cutout with `--fhead`.

For many files, write one identifier on each line of `identifiers.txt`:

In your Session

```bash
while read -r identifier; do
    cadcget -o /arc/projects/PROJECT/raw/ "$identifier"
done < identifiers.txt
```

## Download proprietary data

`cadcget` and `cadcinfo` work without a login unless you pass a credential. For data that is not public yet, pass the certificate that `canfar login cadc` saves:

In your Session

```bash
cadcget --cert ~/.ssl/cadcproxy.pem -o /arc/projects/PROJECT/raw/ CFHT/806045o.fits.fz
```

Without the CANFAR client, `cadc-get-cert -u USERNAME` writes the same file. Your CADC account must be in a [group](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md>) that has access to the data.

## Find observations with a query

`cadc-tap` sends queries in the Astronomical Data Query Language (ADQL) over the Table Access Protocol (TAP). Name the service with `-s`:

| Service | Content |
| --- | --- |
| `ivo://cadc.nrc.ca/argus` | The metadata of the observations, in the Common Archive Observation Model (CAOM) |
| `ivo://cadc.nrc.ca/youcat` | The catalogues of users. `cadc-tap` queries it when you leave out `-s`. |

Read the schema first, so that you take the column names from the service:

```bash
cadc-tap schema -s ivo://cadc.nrc.ca/argus
cadc-tap schema -s ivo://cadc.nrc.ca/argus caom2.Observation
```

Then send the query. This example writes at most 100 CFHT observations to a CSV file:

```bash
cadc-tap query -s ivo://cadc.nrc.ca/argus -f csv -o observations.csv -m 100 \
    "SELECT observationID, collection FROM caom2.Observation WHERE collection = 'CFHT'"
```

The result names observations, not files. To download files that a query finds, select `planeURI` from `caom2.Plane` and pass each value to the download service of CADC. The [TAP page of CADC](<https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/doc/tap/>) has a script that does both, under **Downloading Data**.

These options and rules apply to a query:

- `-f` selects the format: `tsv`, which is the default, `csv`, or `VOTable`.
- `-o` writes to a file, and `-m` limits the number of rows.
- A query stops after two minutes. `--timeout MINUTES` changes that.
- `cadc-tap` uses an entry for the service in `~/.netrc`, then `~/.ssl/cadcproxy.pem`, and else no login. `-a` forces a query without a login.

## Download from Python

The package `cadcdata` has the same functions in Python:

```python
import os

from cadcdata import StorageInventoryClient
from cadcutils import net

certificate = os.path.join(os.environ["HOME"], ".ssl/cadcproxy.pem")
client = StorageInventoryClient(net.Subject(certificate=certificate))
print(client.cadcinfo("CFHT/806045o.fits.fz"))

os.makedirs("/arc/projects/PROJECT/raw", exist_ok=True)
client.cadcget("CFHT/806045o.fits.fz", dest="/arc/projects/PROJECT/raw/")
```

`StorageInventoryClient()` without an argument works without a login. `dest` takes a file name, an existing directory, or a file object that is open for writing.
