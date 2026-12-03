# VITA appointment reservation system

from the project folder on a mac, run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

test the sample slot in a second terminal:

```sh
curl http://127.0.0.1:8000/slots
```

[swagger](http://127.0.0.1:8000/docs) · [class starter](https://github.com/nzido/CISC260-STEM-Book-Management-System/blob/main/fastapi-setup/main.py)
