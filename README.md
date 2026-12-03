# VITA appointment reservation system

[open swagger](http://127.0.0.1:8000/docs)

if the server is stopped, run this from the project folder and leave the terminal open:

```sh
.venv/bin/python -m uvicorn main:app --reload
```

in swagger, click `GET /slots`, **try it out**, then **execute**.

<details>
<summary>first-time setup and terminal test</summary>

on a new mac, run these once before starting the server:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

to test from another terminal while the server is running:

```sh
curl http://127.0.0.1:8000/slots
```

[class starter](https://github.com/nzido/CISC260-STEM-Book-Management-System/blob/main/fastapi-setup/main.py)

</details>
