# shiny hunt

## Setup

```bash
python3 -m venv nxbt_env
source nxbt_env/bin/activate
pip install -r requirements.txt
pip install --no-deps nxbt==0.1.4
```

`nxbt` is installed with `--no-deps` so it does not pull in the old, vulnerable
packages for its web app and terminal interface, which this project does not use.
`pip check` will report them as missing.

If `dbus-python` fails to build, install the system headers first:
`sudo apt install libdbus-1-dev libglib2.0-dev`

## Run

```bash
sudo nxbt_env/bin/python main.py
```
