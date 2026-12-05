name: B3 Closed-Loop Test
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
      - name: Configure Git
        run: |
          git config --global user.email "ci@example.com"
          git config --global user.name "B3 CI"
          git -C target_app config user.email "ci@example.com"
          git -C target_app config user.name "B3 CI"
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
      - name: Run test
        run: python3 test_closed_loop.py
