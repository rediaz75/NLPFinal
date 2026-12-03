# Build Image, Python Version and Dependencies

Sources:
- https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- https://docs.netlify.com/build/configure-builds/manage-dependencies/

## Build image
> "Our current build is based on Ubuntu version 24.04 (also called Noble Numbat)"

| Language/tool | Default | How to set |
|---------------|---------|-----------|
| Python | `3.x` (any official version) | `PYTHON_VERSION` env var, `runtime.txt`, or `Pipfile` |
| pip | matches the installed Python | — |
| Node.js | `24` | `.nvmrc`, `.node-version`, `NODE_VERSION`, or the UI |

## Python version
> "You can choose the Python version we use to build your site in one of the following ways:
> - Set a `PYTHON_VERSION` environment variable.
> - Add a `runtime.txt` file to the site's base directory in your repository. The file must include the version number only: `x.y`, with no trailing newline.
> - Use Pipenv to specify a version and save it to a `Pipfile`"

> "If the site's base directory includes both a `runtime.txt` file and a `Pipfile`, Netlify will use the version specified in `runtime.txt`."

**Project choice:** `PYTHON_VERSION = "3.12"` in `netlify.toml` `[build.environment]`. It is visible in code review and avoids the `runtime.txt` no-newline trap. spaCy 3.8 publishes wheels for 3.12.

## Python dependencies
> "If you manage your Python dependencies using pip, you can generate a list of them by running ... `pip freeze > requirements.txt` This creates a `requirements.txt` file that Netlify will use to install your dependencies by running `pip install`."

> "If the site's base directory includes both a `requirements.txt` and a `Pipfile`, Netlify will run `pip install` to install the dependencies in `requirements.txt`, and ignore the dependencies in the `Pipfile`."

## Dependency cache
> "The first build you do can take some time while we install all of your dependencies. After the initial build, we'll cache the dependencies so we don't have to install them every time you push an update."

> "If a build fails, it's worth retrying with a cleared build cache"

## Not confirmed
The exact build time limit for our plan was not found in the docs we read. Keep the NLP step under about 5 minutes and watch the deploy log timings.
