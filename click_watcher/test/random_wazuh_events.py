import random
import json
import argparse
from datetime import UTC, datetime

LOG_FILE = "wazuh_random.log"

messages = [
    "sshd: Accepted password for user root from 192.168.1.10 port 52222 ssh2",
    "sshd: Failed password for invalid user admin from 10.0.0.15 port 443 ssh2",
    "systemd: Started Session 55 of user ubuntu",
    "sudo: user : TTY=pts/2 ; PWD=/home/user ; COMMAND=/usr/bin/apt update",
    "kernel: Port scan detected from 172.16.0.8",
    "ossec: File integrity monitoring alert: /etc/passwd modified",
    "ossec: Possible brute force attack detected",
]

rules_ids = [5715, 5502, 5400, 5302, 5540, 5901, 6001]

def generate_log():
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    log = {
        "timestamp": now,
        "rule": {
            "id": random.choice(rules_ids),
            "level": random.randint(2, 16)
        },
        "agent": {
            "id": str(random.randint(1, 7)),
            "name": random.choice(["srv-web", "db01", "proxy", "mail", "ubuntu", "win01", "win02"])
        },
        "data": {
            "test": "str",
            "test_array": ["1", "_", "x", ",", "\\"],
            "test_obj": {"test_obj": "ok"},
            "test_int": 123,
            "test_bool": True
        },
        "manager": {"name": random.choice(['wz-0', 'wz-1', 'wz-2', 'wz-3'])},
        "full_log": random.choice(messages),
        "decoder": { "name": "syslog"},
        "location": "/var/log/syslog"
    }
    
    return json.dumps(log)

def write_logs(count):
    for i in range(count):
        log = generate_log()
        with open(LOG_FILE, "a") as f:
            f.write(log + "\n")

        print(f"Log {i+1}/{count}:", log)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate random Wazuh events")
    parser.add_argument("count", type=int, help="Number of events to generate")
    parser.add_argument("--output", "-o", default=LOG_FILE, help=f"Output file (default: {LOG_FILE})")

    args = parser.parse_args()

    if args.output != LOG_FILE:
        LOG_FILE = args.output

    write_logs(args.count)
