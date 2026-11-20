# Oracle Cloud Always Free: BTC collector (Ubuntu ARM64)

**Scope:** public BTCUSDT spot trades from Binance and Bybit into local JSONL files. No exchange account, order placement, broker credentials, Confluent resources, or cost-incurring cloud resources are automatically created by these files.

## 0. Confirm instance details and free-tier eligibility

- In the OCI console, check your **home region**, available Always Free shapes, **quota**, and the billing/free-tier indicators. Do not assume a particular OCPU/RAM/boot-volume combination is free for every account.
- Provision a small Ubuntu ARM64 instance using an **Always Free eligible** shape only. Leave 22/TCP open only from your own source IP if you need SSH. **Do not open public ports 80, 443, 8080, 9092** for this collector.
- Select an SSH key. Never put private keys, tokens, or passwords in the repo.
- There is no need for a public inbound application port; the collector only makes outbound WebSocket connections to Binance and Bybit.
- Before relying on this system, verify the instance's outbound Internet access, DNS, and exchange restrictions; some cloud IPs may be blocked by the venues.
- Default account username for Ubuntu images is commonly `ubuntu`, but verify your actual image/user.

## 1. SSH into the VM

```bash
ssh -i ~/.ssh/YOUR_PRIVATE_KEY ubuntu@YOUR_PUBLIC_IP
```

Replace placeholders locally. No credentials should be posted into ChatGPT.

## 2. Install

```bash
sudo apt-get update
sudo apt-get install -y git python3 python3-venv
cd /home/ubuntu
git clone https://github.com/youmix/stream-trader-ai.git
cd stream-trader-ai
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-btc.txt
.venv/bin/python -m unittest discover -s tests -v
mkdir -p data/btc
```

The repository is private, so `git clone` requires GitHub authorization. Use SSH deploy keys or a short-lived GitHub credential securely on the VM, or transfer the project over SCP. Do not paste a GitHub personal access token into a command logged to shell history.

## 3. Smoke-test interactive collection BEFORE daemonizing

```bash
timeout 40s .venv/bin/python -m services.btc_collector --output data/btc --duration-hours 0
ls -lh data/btc
head -n 1 data/btc/*.jsonl
```

`timeout` may exit with status 124 intentionally. Expect files for `binance_spot` and `bybit_spot` only if their outbound WebSocket connections succeed and trades occur. Check for reconnect errors.

## 4. Run with systemd (24/7 while VM is running)

For the provided service file, the checkout must be at `/home/ubuntu/stream-trader-ai`, the Linux username must be `ubuntu`, and `data/btc` must exist. Edit the service paths/user if needed.

```bash
sudo cp deploy/oracle/stream-trader-btc.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now stream-trader-btc.service
sudo systemctl status stream-trader-btc.service
sudo journalctl -u stream-trader-btc.service -f
```

The process is set to run without a duration limit. `systemd` restarts it after crashes/reboots. Be aware of websocket disconnect gaps and potential duplicate trades from appended files.

## 5. Inspect and stop

```bash
du -sh data/btc
find data/btc -type f -name '*.jsonl' -printf '%f %s bytes\n'
sudo journalctl -u stream-trader-btc.service --since '1 hour ago'
sudo systemctl stop stream-trader-btc.service
sudo systemctl disable stream-trader-btc.service
```

Files are excluded from Git by `.gitignore`. Back them up off-VM if the research matters, because free compute can be unavailable, reclaimed under provider policies, or lost. Avoid committing large raw trade files to GitHub.

## 6. Boundaries

- Collector is **not** hooked into Kafka/Flink or an AI model.
- No order execution, automatic funding, and no return calculations.
- Historical gaps and deduplication are **not** automatically repaired.
- Disk growth should be monitored daily; the initial collector does not implement storage quotas or retention.
- For the weekend experiment, export the venue files for offline analysis after collection.
- Don't assume Bybit/Binance WebSocket access works from the Oracle VM until a smoke test confirms it.
