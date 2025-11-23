# Setup
- Create a python venv : `python3 -m venv ./venv`
- activate the venv : `source ./venv/bin/activate`
- install dependancies : 
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
- set values in `database.py` and `bot.py`
    - DATABASE_URL
    - TOKEN
    - GUILD_ID
    - CHANNEL_ID
    - ALLOWED_COMMAND_CHANNEL

- start the bot with `python bot.py`

# Use systemd to create a service
- use the content of the `cargo-bot.service` file (replace <path_to_script> with the app path )
```bash
sudo nano /etc/systemd/system/cargo-bot.service
sudo systemctl daemon-reload
sudo systemctl enable cargo-bot.service
sudo systemctl start cargo-bot.service
```

- you can use ` journalctl -u cargo-bot.service -f` to track logs