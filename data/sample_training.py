def hello_world():
    print("Hello, World!")

def add_numbers(a, b):
    return a + b

class Calculator:
    def __init__(self):
        self.result = 0

    def add(self, x):
        self.result += x
        return self

    def subtract(self, x):
        self.result -= x
        return self

    def multiply(self, x):
        self.result *= x
        return self

    def get_result(self):
        return self.result

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n-1)

def is_prime(num):
    if num < 2:
        return False
    for i in range(2, int(num**0.5) + 1):
        if num % i == 0:
            return False
    return True

def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)

def find_max(arr):
    if not arr:
        return None
    max_val = arr[0]
    for num in arr:
        if num > max_val:
            max_val = num
    return max_val

def find_min(arr):
    if not arr:
        return None
    min_val = arr[0]
    for num in arr:
        if num < min_val:
            min_val = num
    return min_val

def reverse_string(s):
    return s[::-1]

def is_palindrome(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]

def count_vowels(s):
    vowels = "aeiouAEIOU"
    count = 0
    for char in s:
        if char in vowels:
            count += 1
    return count

def capitalize_words(s):
    return " ".join(word.capitalize() for word in s.split())

def flatten_list(nested):
    flat = []
    for item in nested:
        if isinstance(item, list):
            flat.extend(flatten_list(item))
        else:
            flat.append(item)
    return flat

def remove_duplicates(arr):
    seen = set()
    result = []
    for item in arr:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result

def dictionary_sort(d):
    return dict(sorted(d.items()))

def merge_dictionaries(d1, d2):
    return {**d1, **d2}

def read_file(path):
    with open(path, 'r') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w') as f:
        f.write(content)

def file_exists(path):
    import os
    return os.path.exists(path)

def list_files(directory):
    import os
    return os.listdir(directory)

def create_directory(path):
    import os
    os.makedirs(path, exist_ok=True)

def get_file_size(path):
    import os
    return os.path.getsize(path)

def get_current_directory():
    import os
    return os.getcwd()

def change_directory(path):
    import os
    os.chdir(path)

def run_command(command):
    import subprocess
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout, result.stderr

def get_environment_variable(name):
    import os
    return os.environ.get(name)

def set_environment_variable(name, value):
    import os
    os.environ[name] = value

def get_timestamp():
    from datetime import datetime
    return datetime.now().isoformat()

def format_date(dt, fmt="%Y-%m-%d"):
    return dt.strftime(fmt)

def parse_date(date_string, fmt="%Y-%m-%d"):
    from datetime import datetime
    return datetime.strptime(date_string, fmt)

def add_days(dt, days):
    from datetime import timedelta
    return dt + timedelta(days=days)

def get_day_of_week(dt):
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return days[dt.weekday()]

def is_weekend(dt):
    return dt.weekday() >= 5

def calculate_age(birth_date):
    from datetime import date
    today = date.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def generate_password(length=12):
    import random
    import string
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.choice(characters) for _ in range(length))

def generate_random_number(min_val, max_val):
    import random
    return random.randint(min_val, max_val)

def shuffle_list(arr):
    import random
    shuffled = arr.copy()
    random.shuffle(shuffled)
    return shuffled

def sample_list(arr, k):
    import random
    return random.sample(arr, k)

def calculate_mean(arr):
    return sum(arr) / len(arr)

def calculate_median(arr):
    sorted_arr = sorted(arr)
    n = len(sorted_arr)
    if n % 2 == 0:
        return (sorted_arr[n//2 - 1] + sorted_arr[n//2]) / 2
    else:
        return sorted_arr[n//2]

def calculate_std(arr):
    import math
    mean = calculate_mean(arr)
    variance = sum((x - mean) ** 2 for x in arr) / len(arr)
    return math.sqrt(variance)

def correlation(x, y):
    import math
    n = len(x)
    mean_x = sum(x) / n
    mean_y = sum(y) / n
    cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y)) / n
    std_x = math.sqrt(sum((xi - mean_x) ** 2 for xi in x) / n)
    std_y = math.sqrt(sum((yi - mean_y) ** 2 for yi in y) / n)
    return cov / (std_x * std_y)

def linear_regression(x, y):
    n = len(x)
    mean_x = sum(x) / n
    mean_y = sum(y) / n
    cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y)) / n
    var_x = sum((xi - mean_x) ** 2 for xi in x) / n
    slope = cov / var_x
    intercept = mean_y - slope * mean_x
    return slope, intercept

def matrix_multiply(a, b):
    rows_a, cols_a = len(a), len(a[0])
    rows_b, cols_b = len(b), len(b[0])
    if cols_a != rows_b:
        raise ValueError("Cannot multiply matrices")
    result = [[0 for _ in range(cols_b)] for _ in range(rows_a)]
    for i in range(rows_a):
        for j in range(cols_b):
            for k in range(cols_a):
                result[i][j] += a[i][k] * b[k][j]
    return result

def transpose_matrix(matrix):
    return [list(row) for row in zip(*matrix)]

def determinant_2x2(matrix):
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]

def inverse_2x2(matrix):
    det = determinant_2x2(matrix)
    if det == 0:
        raise ValueError("Matrix is singular")
    return [[matrix[1][1]/det, -matrix[0][1]/det],
            [-matrix[1][0]/det, matrix[0][0]/det]]

def dot_product(v1, v2):
    return sum(x * y for x, y in zip(v1, v2))

def cross_product(v1, v2):
    return [v1[1]*v2[2] - v1[2]*v2[1],
            v1[2]*v2[0] - v1[0]*v2[2],
            v1[0]*v2[1] - v1[1]*v2[0]]

def vector_magnitude(v):
    import math
    return math.sqrt(sum(x**2 for x in v))

def normalize_vector(v):
    mag = vector_magnitude(v)
    return [x/mag for x in v]

def distance_between_points(p1, p2):
    import math
    return math.sqrt(sum((a-b)**2 for a, b in zip(p1, p2)))

def angle_between_vectors(v1, v2):
    import math
    dot = dot_product(v1, v2)
    mag1 = vector_magnitude(v1)
    mag2 = vector_magnitude(v2)
    return math.acos(dot / (mag1 * mag2))

def create_html_page(title, content):
    return f"""<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
</head>
<body>
    {content}
</body>
</html>"""

def create_css_styles():
    return """
body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background: #f5f5f5;
}
.container {
    max-width: 800px;
    margin: 0 auto;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
h1 {
    color: #333;
}
p {
    line-height: 1.6;
    color: #666;
}
"""

def create_api_endpoint(path, method="GET"):
    return f"""from fastapi import FastAPI

app = FastAPI()

@app.{method.lower()}("{path}")
async def handler():
    return {{"message": "Hello, World!"}}
"""

def create_database_connection(host, port, database):
    return f"""import psycopg2

def connect():
    conn = psycopg2.connect(
        host="{host}",
        port={port},
        database="{database}"
    )
    return conn
"""

def create_redis_connection(host, port):
    return f"""import redis

def connect():
    r = redis.Redis(
        host="{host}",
        port={port},
        decode_responses=True
    )
    return r
"""

def create_kafka_producer(bootstrap_servers):
    return f"""from kafka import KafkaProducer

def create_producer():
    producer = KafkaProducer(
        bootstrap_servers='{bootstrap_servers}'
    )
    return producer
"""

def create_celery_app():
    return """from celery import Celery

app = Celery('tasks', broker='redis://localhost:6379/0')

@app.task
def add(x, y):
    return x + y
"""

def create_flask_app():
    return """from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def hello():
    return jsonify({"message": "Hello, World!"})

if __name__ == '__main__':
    app.run(debug=True)
"""

def create_django_view():
    return """from django.http import JsonResponse

def hello_view(request):
    return JsonResponse({"message": "Hello, World!"})
"""

def createReactComponent(name):
    return f"""import React from 'react';

const {name} = () => {{
  return (
    <div>
      <h1>{name}</h1>
    </div>
  );
}};

export default {name};
"""

def createVueComponent(name):
    return f"""<template>
  <div>
    <h1>{{{{ name }}}}</h1>
  </div>
</template>

<script>
export default {{
  name: '{name}',
  data() {{
    return {{
      name: '{name}'
    }};
  }}
}};
</script>
"""

def createAngularComponent(name):
    return f"""import {{ Component }} from '@angular/core';

@Component({{
  selector: 'app-{name.lower()}',
  template: `
    <div>
      <h1>{{{{ name }}}}</h1>
    </div>
  `
}})
export class {name}Component {{
  name = '{name}';
}}
"""

def createUnitTest(test_name, function_name):
    return f"""import unittest

class Test{function_name.title()}(unittest.TestCase):
    def test_{test_name}(self):
        # Arrange
        expected = 42

        # Act
        result = {function_name}()

        # Assert
        self.assertEqual(result, expected)

if __name__ == '__main__':
    unittest.main()
"""

def createPytestTest(test_name, function_name):
    return f"""def test_{test_name}():
    # Arrange
    expected = 42

    # Act
    result = {function_name}()

    # Assert
    assert result == expected
"""

def createMockData(num_items=10):
    import json
    data = []
    for i in range(num_items):
        data.append({
            "id": i + 1,
            "name": f"Item {{i + 1}}",
            "description": f"Description for item {{i + 1}}",
            "value": i * 10
        })
    return json.dumps(data, indent=2)

def createYAMLConfig():
    return """server:
  host: localhost
  port: 8000

database:
  host: localhost
  port: 5432
  name: mydb

redis:
  host: localhost
  port: 6379

logging:
  level: INFO
  file: app.log
"""

def createDockerCompose():
    return """version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis

  db:
    image: postgres:14
    environment:
      POSTGRES_DB: mydb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
"""

def createMakefile():
    return """.PHONY: install test lint run

install:
\tpip install -r requirements.txt

test:
\tpytest tests/ -v

lint:
\truff check .

run:
\tpython main.py

docker-build:
\tdocker-compose build

docker-up:
\tdocker-compose up -d

docker-down:
\tdocker-compose down
"""

def createGitHubActions():
    return """name: CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    - name: Run tests
      run: |
        pytest tests/ -v
"""

def createGitignore():
    return """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Project
.env
*.log
checkpoints/
.memory/
"""

def createReadme():
    return """# MyLLM

A personal AI coding assistant built from scratch.

## Features

- Natural language code generation
- File operations (read, write, edit)
- Git integration
- Web search
- Smart memory system
- CLI and Web UI

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### CLI Mode
```bash
python main.py
```

### Training
```bash
python main.py --train data/training.txt
```

### Web UI
```bash
python web_ui.py
```

## Architecture

- Transformer model (7B parameters)
- BPE tokenizer
- ReAct agent loop
- Smart memory system
- Context windowing

## License

MIT
"""

if __name__ == "__main__":
    print("Training data examples loaded successfully!")
    print(f"Total functions: {len([x for x in dir() if not x.startswith('_')])}")
