# Click Watcher

Filebeat replacement for monitoring JSON file changes and send over websocket

Sync:
```sh
uv sync
```

Basic Run:
```sh
uv run main.py -u 'ws://127.0.0.1:3000/ws' 
```

Help:
```sh
uv run main.py --help
```

Specify File:
```sh
uv run main.py -u 'ws://127.0.0.1:3000/ws'  -f /var/ossec/logs/alerts/alerts.json
```

Generate wazuh alerts Test: 
```sh
uv run test/random_wazuh_events.py <number of events> -o <./alerts.json>
```
