from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json
for count in [2, 1]:
    request = Request("http://127.0.0.1:8384/books/1/loans",
                      json.dumps({"count": count}).encode(),
                      {"Content-Type": "application/json"})
    try:
        result = urlopen(request, timeout=4)
    except HTTPError as error:
        result = error
    print(result.status, json.load(result))
