from fastapi import FastAPI

app = FastAPI()


@app.get("/slots")
def slots():
    return {"site": "hartwick campus",
             "date": "2027-02-01",
               "time":"6-7pm"}
