# In Development

This project is under development. I Will change this everything in future.

# Project

For a while, this project will not handle Multi Tenant because is only for proof of concept. but, if you want, contact me please :)

Technologies: NodeJS, NestJS, Websocket, Webhook

Install:
```sh
npm i
```

and

Run: 
```sh
npm run start
```

```mermaid
flowchart TD;
    logs['alerts.json']  <-- "send alerts" --> click_watcher
    click_watcher -- "websocket" --> click_server
    click_server --> ClickHouse
    click_scheduler <--"get context alerts"--> ClickHouse
    click_scheduler --> click_server
    click_server --> webhook
```

## Alert Creation for Scheduler

POST /alert
{
    "name": "alert name",
    "description":"",
    "level": 1-10,
    "datetime": "",
    "logs": []
}

## Websocket for wazuh alerts

Endpoint: /wz
Only support wazuh json format
{
    ...
}


## Webhook

```json
// config.json
{
    "webhooks": [
        {
            "name": "xxx",
            "desc": "...",
            "url": "...",
            "verify": False,
            "alert": {
                "level": ">=6",
                "ids": ["123"],
                "groups": ["attack"],
            }
        }
    ]
}
```

